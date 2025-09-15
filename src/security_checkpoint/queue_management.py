from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime, timedelta
import json
import os
import uuid
import math
import random

from .security_checkpoint_manager import SecurityCheckpointManager
from .security_event import SecurityEvent, SecurityEventType


class QueueStatus:
    """Enum-like class for queue status."""
    NORMAL = "normal"
    BUSY = "busy"
    CONGESTED = "congested"
    CRITICAL = "critical"


class PassengerQueue:
    """Represents a queue of passengers at a security checkpoint lane."""
    
    def __init__(self, lane_id: str, max_capacity: int = 100):
        """Initialize a passenger queue.
        
        Args:
            lane_id: ID of the security lane
            max_capacity: Maximum capacity of the queue
        """
        self.lane_id = lane_id
        self.max_capacity = max_capacity
        self.passengers = []  # List of passenger IDs
        self.wait_times = {}  # Map of passenger ID to entry timestamp
        self.processed_passengers = {}  # Map of passenger ID to processing data
        self.created_at = datetime.now()
        self.last_updated = datetime.now()
    
    def add_passenger(self, passenger_id: str) -> bool:
        """Add a passenger to the queue.
        
        Args:
            passenger_id: ID of the passenger
            
        Returns:
            True if passenger was added, False if queue is full
        """
        if len(self.passengers) >= self.max_capacity:
            return False
        
        self.passengers.append(passenger_id)
        self.wait_times[passenger_id] = datetime.now()
        self.last_updated = datetime.now()
        return True
    
    def remove_passenger(self, passenger_id: str) -> bool:
        """Remove a passenger from the queue.
        
        Args:
            passenger_id: ID of the passenger
            
        Returns:
            True if passenger was removed, False if not found
        """
        if passenger_id not in self.passengers:
            return False
        
        self.passengers.remove(passenger_id)
        
        # Calculate wait time and store in processed_passengers
        if passenger_id in self.wait_times:
            entry_time = self.wait_times[passenger_id]
            exit_time = datetime.now()
            wait_time = (exit_time - entry_time).total_seconds()
            
            self.processed_passengers[passenger_id] = {
                "entry_time": entry_time,
                "exit_time": exit_time,
                "wait_time": wait_time
            }
            
            del self.wait_times[passenger_id]
        
        self.last_updated = datetime.now()
        return True
    
    def get_queue_length(self) -> int:
        """Get the current length of the queue.
        
        Returns:
            Number of passengers in the queue
        """
        return len(self.passengers)
    
    def get_average_wait_time(self, time_window: int = 60) -> float:
        """Get the average wait time for processed passengers.
        
        Args:
            time_window: Time window in minutes to consider
            
        Returns:
            Average wait time in seconds
        """
        # Calculate cutoff time
        cutoff_time = datetime.now() - timedelta(minutes=time_window)
        
        # Get wait times for passengers processed within the time window
        recent_wait_times = [
            data["wait_time"] for passenger_id, data in self.processed_passengers.items()
            if data["exit_time"] >= cutoff_time
        ]
        
        if not recent_wait_times:
            # If no recent data, estimate from current queue
            current_wait_times = [
                (datetime.now() - entry_time).total_seconds()
                for entry_time in self.wait_times.values()
            ]
            
            if not current_wait_times:
                return 0.0
            
            return sum(current_wait_times) / len(current_wait_times)
        
        return sum(recent_wait_times) / len(recent_wait_times)
    
    def get_estimated_wait_time(self, processing_rate: float = None) -> float:
        """Get the estimated wait time for a new passenger.
        
        Args:
            processing_rate: Average number of passengers processed per minute
            
        Returns:
            Estimated wait time in seconds
        """
        queue_length = self.get_queue_length()
        
        if queue_length == 0:
            return 0.0
        
        if processing_rate is None:
            # Calculate processing rate from recent data
            avg_wait_time = self.get_average_wait_time()
            if avg_wait_time > 0:
                # Estimate processing rate based on average wait time
                processing_rate = 60.0 / (avg_wait_time / queue_length)
            else:
                # Default processing rate: 10 passengers per minute
                processing_rate = 10.0
        
        # Estimate wait time based on queue length and processing rate
        return (queue_length / processing_rate) * 60.0
    
    def get_status(self) -> str:
        """Get the status of the queue.
        
        Returns:
            Queue status (normal, busy, congested, critical)
        """
        capacity_percentage = (len(self.passengers) / self.max_capacity) * 100
        
        if capacity_percentage < 25:
            return QueueStatus.NORMAL
        elif capacity_percentage < 50:
            return QueueStatus.BUSY
        elif capacity_percentage < 75:
            return QueueStatus.CONGESTED
        else:
            return QueueStatus.CRITICAL
    
    def get_passenger_wait_time(self, passenger_id: str) -> Optional[float]:
        """Get the current wait time for a specific passenger.
        
        Args:
            passenger_id: ID of the passenger
            
        Returns:
            Wait time in seconds, or None if passenger not in queue
        """
        if passenger_id not in self.wait_times:
            return None
        
        entry_time = self.wait_times[passenger_id]
        current_time = datetime.now()
        
        return (current_time - entry_time).total_seconds()
    
    def clear_old_data(self, max_age_hours: int = 24) -> None:
        """Clear processed passenger data older than the specified age.
        
        Args:
            max_age_hours: Maximum age of data to keep in hours
        """
        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        
        # Remove old processed passenger data
        self.processed_passengers = {
            passenger_id: data for passenger_id, data in self.processed_passengers.items()
            if data["exit_time"] >= cutoff_time
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the queue to a dictionary.
        
        Returns:
            Dictionary representation of the queue
        """
        return {
            "lane_id": self.lane_id,
            "max_capacity": self.max_capacity,
            "queue_length": len(self.passengers),
            "status": self.get_status(),
            "average_wait_time": self.get_average_wait_time(),
            "estimated_wait_time": self.get_estimated_wait_time(),
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat()
        }


class QueueManager:
    """Manages passenger queues at security checkpoints."""
    
    def __init__(self, security_manager: SecurityCheckpointManager):
        """Initialize the queue manager.
        
        Args:
            security_manager: Security checkpoint manager
        """
        self.security_manager = security_manager
        self.queues = {}  # Map of lane ID to PassengerQueue
        self.checkpoint_queues = {}  # Map of checkpoint ID to list of lane IDs
        self.data_directory = None
        
        # Initialize queues for existing lanes
        self._initialize_queues()
    
    def set_data_directory(self, directory: str) -> None:
        """Set the directory for storing queue data.
        
        Args:
            directory: Directory path
        """
        self.data_directory = directory
        
        # Create directory if it doesn't exist
        if not os.path.exists(self.data_directory):
            os.makedirs(self.data_directory)
    
    def _initialize_queues(self) -> None:
        """Initialize queues for existing lanes."""
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        for checkpoint in checkpoints:
            # Get lanes for the checkpoint
            lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint.id)
            
            # Create queues for each lane
            lane_ids = []
            for lane in lanes:
                if lane.id not in self.queues:
                    self.queues[lane.id] = PassengerQueue(lane.id)
                lane_ids.append(lane.id)
            
            # Store checkpoint-lane mapping
            self.checkpoint_queues[checkpoint.id] = lane_ids
    
    def add_passenger(self, lane_id: str, passenger_id: str) -> bool:
        """Add a passenger to a lane queue.
        
        Args:
            lane_id: ID of the security lane
            passenger_id: ID of the passenger
            
        Returns:
            True if passenger was added, False if queue is full or lane not found
        """
        if lane_id not in self.queues:
            # Check if lane exists
            lane = self.security_manager.get_lane_by_id(lane_id)
            if not lane:
                return False
            
            # Create queue for the lane
            self.queues[lane_id] = PassengerQueue(lane_id)
            
            # Update checkpoint-lane mapping
            if lane.checkpoint_id not in self.checkpoint_queues:
                self.checkpoint_queues[lane.checkpoint_id] = []
            
            if lane_id not in self.checkpoint_queues[lane.checkpoint_id]:
                self.checkpoint_queues[lane.checkpoint_id].append(lane_id)
        
        # Add passenger to the queue
        result = self.queues[lane_id].add_passenger(passenger_id)
        
        # Create security event
        if result:
            lane = self.security_manager.get_lane_by_id(lane_id)
            if lane:
                event = SecurityEvent(
                    event_type=SecurityEventType.PASSENGER_ENTERED_QUEUE,
                    checkpoint_id=lane.checkpoint_id,
                    lane_id=lane_id,
                    passenger_id=passenger_id,
                    timestamp=datetime.now()
                )
                self.security_manager.add_event(event)
        
        return result
    
    def remove_passenger(self, lane_id: str, passenger_id: str) -> bool:
        """Remove a passenger from a lane queue.
        
        Args:
            lane_id: ID of the security lane
            passenger_id: ID of the passenger
            
        Returns:
            True if passenger was removed, False if not found
        """
        if lane_id not in self.queues:
            return False
        
        # Remove passenger from the queue
        result = self.queues[lane_id].remove_passenger(passenger_id)
        
        # Create security event
        if result:
            lane = self.security_manager.get_lane_by_id(lane_id)
            if lane:
                # Get wait time from processed passengers
                wait_time = None
                if passenger_id in self.queues[lane_id].processed_passengers:
                    wait_time = self.queues[lane_id].processed_passengers[passenger_id]["wait_time"]
                
                event = SecurityEvent(
                    event_type=SecurityEventType.PASSENGER_EXITED_QUEUE,
                    checkpoint_id=lane.checkpoint_id,
                    lane_id=lane_id,
                    passenger_id=passenger_id,
                    timestamp=datetime.now(),
                    wait_time=wait_time
                )
                self.security_manager.add_event(event)
        
        return result
    
    def get_queue(self, lane_id: str) -> Optional[PassengerQueue]:
        """Get a queue for a lane.
        
        Args:
            lane_id: ID of the security lane
            
        Returns:
            PassengerQueue object, or None if not found
        """
        return self.queues.get(lane_id)
    
    def get_checkpoint_queues(self, checkpoint_id: str) -> List[PassengerQueue]:
        """Get all queues for a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            List of PassengerQueue objects
        """
        if checkpoint_id not in self.checkpoint_queues:
            return []
        
        return [self.queues[lane_id] for lane_id in self.checkpoint_queues[checkpoint_id] 
                if lane_id in self.queues]
    
    def get_checkpoint_queue_status(self, checkpoint_id: str) -> Dict[str, Any]:
        """Get the overall queue status for a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            Queue status information
        """
        queues = self.get_checkpoint_queues(checkpoint_id)
        
        if not queues:
            return {
                "checkpoint_id": checkpoint_id,
                "total_passengers": 0,
                "average_wait_time": 0.0,
                "status": QueueStatus.NORMAL,
                "lane_statuses": {}
            }
        
        # Calculate total passengers
        total_passengers = sum(queue.get_queue_length() for queue in queues)
        
        # Calculate average wait time
        wait_times = [queue.get_average_wait_time() for queue in queues]
        avg_wait_time = sum(wait_times) / len(wait_times) if wait_times else 0.0
        
        # Determine overall status
        statuses = [queue.get_status() for queue in queues]
        if QueueStatus.CRITICAL in statuses:
            overall_status = QueueStatus.CRITICAL
        elif QueueStatus.CONGESTED in statuses:
            overall_status = QueueStatus.CONGESTED
        elif QueueStatus.BUSY in statuses:
            overall_status = QueueStatus.BUSY
        else:
            overall_status = QueueStatus.NORMAL
        
        # Get lane statuses
        lane_statuses = {}
        for queue in queues:
            lane = self.security_manager.get_lane_by_id(queue.lane_id)
            lane_name = f"Lane {lane.lane_number}" if lane else f"Lane {queue.lane_id}"
            
            lane_statuses[queue.lane_id] = {
                "lane_id": queue.lane_id,
                "lane_name": lane_name,
                "queue_length": queue.get_queue_length(),
                "average_wait_time": queue.get_average_wait_time(),
                "estimated_wait_time": queue.get_estimated_wait_time(),
                "status": queue.get_status()
            }
        
        return {
            "checkpoint_id": checkpoint_id,
            "total_passengers": total_passengers,
            "average_wait_time": avg_wait_time,
            "status": overall_status,
            "lane_statuses": lane_statuses
        }
    
    def get_all_queue_statuses(self) -> Dict[str, Dict[str, Any]]:
        """Get queue statuses for all checkpoints.
        
        Returns:
            Map of checkpoint ID to queue status
        """
        statuses = {}
        
        for checkpoint_id in self.checkpoint_queues.keys():
            statuses[checkpoint_id] = self.get_checkpoint_queue_status(checkpoint_id)
        
        return statuses
    
    def optimize_lane_allocation(self, checkpoint_id: str) -> Dict[str, Any]:
        """Optimize lane allocation based on queue lengths and wait times.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            Optimization recommendations
        """
        # Get checkpoint queues
        queues = self.get_checkpoint_queues(checkpoint_id)
        
        if not queues:
            return {
                "checkpoint_id": checkpoint_id,
                "recommendations": [],
                "message": "No queues found for checkpoint"
            }
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        
        # Get queue lengths and wait times
        queue_data = {}
        for queue in queues:
            lane = next((l for l in lanes if l.id == queue.lane_id), None)
            if lane:
                queue_data[lane.id] = {
                    "lane": lane,
                    "queue": queue,
                    "queue_length": queue.get_queue_length(),
                    "wait_time": queue.get_average_wait_time(),
                    "status": queue.get_status()
                }
        
        # Identify lanes that need attention
        recommendations = []
        
        # Check for lanes that should be opened
        closed_lanes = [lane for lane in lanes if lane.status == "closed" and lane.id not in queue_data]
        
        # Check for congested or critical queues
        congested_queues = [data for data in queue_data.values() 
                          if data["status"] in [QueueStatus.CONGESTED, QueueStatus.CRITICAL]]
        
        if congested_queues and closed_lanes:
            # Recommend opening closed lanes
            for lane in closed_lanes[:len(congested_queues)]:
                recommendations.append({
                    "action": "open_lane",
                    "lane_id": lane.id,
                    "reason": f"Queue congestion detected in {len(congested_queues)} lanes"
                })
        
        # Check for underutilized lanes
        normal_queues = [data for data in queue_data.values() 
                       if data["status"] == QueueStatus.NORMAL and data["queue_length"] < 5]
        
        if len(normal_queues) > 1 and len(lanes) > 3:
            # Recommend closing underutilized lanes if there are enough open lanes
            open_lanes = [lane for lane in lanes if lane.status == "open"]
            if len(open_lanes) > 3:
                for data in normal_queues[:2]:  # Limit to 2 recommendations
                    recommendations.append({
                        "action": "close_lane",
                        "lane_id": data["lane"].id,
                        "reason": f"Lane underutilized with only {data['queue_length']} passengers"
                    })
        
        # Check for imbalanced queues
        if len(queue_data) > 1:
            queue_lengths = [data["queue_length"] for data in queue_data.values()]
            avg_length = sum(queue_lengths) / len(queue_lengths)
            
            # Find lanes with much longer queues than average
            imbalanced_lanes = [data for data in queue_data.values() 
                              if data["queue_length"] > avg_length * 1.5 and data["queue_length"] > 10]
            
            for data in imbalanced_lanes:
                recommendations.append({
                    "action": "redirect_passengers",
                    "from_lane_id": data["lane"].id,
                    "reason": f"Queue imbalance detected ({data['queue_length']} vs avg {avg_length:.1f})"
                })
        
        return {
            "checkpoint_id": checkpoint_id,
            "recommendations": recommendations,
            "current_status": self.get_checkpoint_queue_status(checkpoint_id)
        }
    
    def predict_wait_times(self, checkpoint_id: str, 
                         time_periods: int = 6, 
                         period_minutes: int = 15) -> Dict[str, Any]:
        """Predict future wait times based on current trends.
        
        Args:
            checkpoint_id: ID of the checkpoint
            time_periods: Number of future time periods to predict
            period_minutes: Minutes per time period
            
        Returns:
            Wait time predictions
        """
        # Get checkpoint queues
        queues = self.get_checkpoint_queues(checkpoint_id)
        
        if not queues:
            return {
                "checkpoint_id": checkpoint_id,
                "predictions": [],
                "message": "No queues found for checkpoint"
            }
        
        # Get current queue status
        current_status = self.get_checkpoint_queue_status(checkpoint_id)
        
        # Get historical data if available
        historical_data = self._get_historical_data(checkpoint_id)
        
        # Make predictions
        predictions = []
        current_time = datetime.now()
        
        for i in range(1, time_periods + 1):
            prediction_time = current_time + timedelta(minutes=i * period_minutes)
            
            # Predict based on current trends and historical data
            predicted_wait_time = self._predict_wait_time(
                current_status["average_wait_time"],
                prediction_time,
                historical_data
            )
            
            predictions.append({
                "time": prediction_time.isoformat(),
                "predicted_wait_time": predicted_wait_time
            })
        
        return {
            "checkpoint_id": checkpoint_id,
            "current_wait_time": current_status["average_wait_time"],
            "predictions": predictions
        }
    
    def _predict_wait_time(self, current_wait_time: float, 
                         prediction_time: datetime,
                         historical_data: List[Dict[str, Any]]) -> float:
        """Predict wait time for a specific time.
        
        Args:
            current_wait_time: Current average wait time
            prediction_time: Time to predict for
            historical_data: Historical queue data
            
        Returns:
            Predicted wait time in seconds
        """
        # Simple prediction model based on time of day and historical data
        hour = prediction_time.hour
        minute = prediction_time.minute
        day_of_week = prediction_time.weekday()  # 0 = Monday, 6 = Sunday
        
        # Base prediction on current wait time
        predicted_wait_time = current_wait_time
        
        # Adjust based on time of day (simplified model)
        if 6 <= hour < 9:  # Morning rush
            predicted_wait_time *= 1.2
        elif 11 <= hour < 14:  # Lunch time
            predicted_wait_time *= 1.1
        elif 16 <= hour < 19:  # Evening rush
            predicted_wait_time *= 1.3
        elif 22 <= hour or hour < 5:  # Late night/early morning
            predicted_wait_time *= 0.7
        
        # Adjust based on day of week
        if day_of_week >= 5:  # Weekend
            predicted_wait_time *= 1.2
        
        # Adjust based on historical data if available
        if historical_data:
            # Find historical data points close to the prediction time
            similar_time_points = []
            for data_point in historical_data:
                data_time = datetime.fromisoformat(data_point["timestamp"])
                if data_time.hour == hour and abs(data_time.minute - minute) <= 30:
                    similar_time_points.append(data_point)
            
            if similar_time_points:
                # Calculate average historical wait time
                historical_wait_times = [point["average_wait_time"] for point in similar_time_points]
                avg_historical_wait_time = sum(historical_wait_times) / len(historical_wait_times)
                
                # Blend current prediction with historical data
                predicted_wait_time = (predicted_wait_time + avg_historical_wait_time) / 2
        
        # Add some randomness to account for unpredictable factors
        variation = random.uniform(0.9, 1.1)
        predicted_wait_time *= variation
        
        return max(0, predicted_wait_time)  # Ensure non-negative
    
    def _get_historical_data(self, checkpoint_id: str) -> List[Dict[str, Any]]:
        """Get historical queue data for a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            List of historical data points
        """
        if not self.data_directory:
            return []
        
        # Check for historical data file
        data_file = os.path.join(self.data_directory, f"queue_history_{checkpoint_id}.json")
        
        if not os.path.exists(data_file):
            return []
        
        try:
            with open(data_file, "r") as f:
                return json.load(f)
        except Exception:
            return []
    
    def save_queue_data(self) -> None:
        """Save current queue data to files."""
        if not self.data_directory:
            return
        
        # Save checkpoint queue statuses
        for checkpoint_id in self.checkpoint_queues.keys():
            status = self.get_checkpoint_queue_status(checkpoint_id)
            
            # Add timestamp
            status["timestamp"] = datetime.now().isoformat()
            
            # Save to history file
            history_file = os.path.join(self.data_directory, f"queue_history_{checkpoint_id}.json")
            
            history_data = []
            if os.path.exists(history_file):
                try:
                    with open(history_file, "r") as f:
                        history_data = json.load(f)
                except Exception:
                    history_data = []
            
            # Add current status to history
            history_data.append(status)
            
            # Limit history size (keep last 1000 entries)
            if len(history_data) > 1000:
                history_data = history_data[-1000:]
            
            # Save history
            with open(history_file, "w") as f:
                json.dump(history_data, f)
            
            # Save current status
            status_file = os.path.join(self.data_directory, f"queue_status_{checkpoint_id}.json")
            with open(status_file, "w") as f:
                json.dump(status, f)
    
    def clear_old_data(self, max_age_hours: int = 24) -> None:
        """Clear old data from all queues.
        
        Args:
            max_age_hours: Maximum age of data to keep in hours
        """
        for queue in self.queues.values():
            queue.clear_old_data(max_age_hours)
    
    def simulate_passenger_flow(self, checkpoint_id: str, 
                              passengers_per_minute: float,
                              duration_minutes: int = 60) -> Dict[str, Any]:
        """Simulate passenger flow through a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            passengers_per_minute: Average number of passengers arriving per minute
            duration_minutes: Duration of the simulation in minutes
            
        Returns:
            Simulation results
        """
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        open_lanes = [lane for lane in lanes if lane.status == "open"]
        
        if not open_lanes:
            return {
                "checkpoint_id": checkpoint_id,
                "error": "No open lanes available for simulation"
            }
        
        # Initialize simulation data
        simulation_data = {
            "checkpoint_id": checkpoint_id,
            "passengers_per_minute": passengers_per_minute,
            "duration_minutes": duration_minutes,
            "total_passengers": 0,
            "processed_passengers": 0,
            "average_wait_time": 0.0,
            "max_wait_time": 0.0,
            "lane_data": {}
        }
        
        # Initialize lane data
        for lane in open_lanes:
            simulation_data["lane_data"][lane.id] = {
                "lane_id": lane.id,
                "passengers": 0,
                "processed": 0,
                "average_wait_time": 0.0,
                "max_wait_time": 0.0,
                "queue_length": 0
            }
        
        # Simulate passenger flow
        total_wait_time = 0.0
        max_wait_time = 0.0
        total_passengers = 0
        
        # Estimate processing rates for each lane
        processing_rates = {}
        for lane in open_lanes:
            # Base processing rate on lane type
            if lane.lane_type == "standard":
                rate = 10.0  # passengers per minute
            elif lane.lane_type == "premium":
                rate = 15.0
            elif lane.lane_type == "express":
                rate = 20.0
            else:
                rate = 10.0
            
            # Add some randomness
            processing_rates[lane.id] = rate * random.uniform(0.9, 1.1)
        
        # Run simulation
        for minute in range(duration_minutes):
            # Generate new passengers
            new_passengers = int(passengers_per_minute * random.uniform(0.8, 1.2))
            total_passengers += new_passengers
            
            # Distribute passengers to lanes
            for _ in range(new_passengers):
                # Find lane with shortest queue
                shortest_queue_lane = min(
                    open_lanes,
                    key=lambda lane: simulation_data["lane_data"][lane.id]["queue_length"]
                )
                
                # Add passenger to lane
                lane_data = simulation_data["lane_data"][shortest_queue_lane.id]
                lane_data["passengers"] += 1
                lane_data["queue_length"] += 1
            
            # Process passengers in each lane
            for lane in open_lanes:
                lane_data = simulation_data["lane_data"][lane.id]
                processing_rate = processing_rates[lane.id]
                
                # Calculate how many passengers can be processed this minute
                processed = min(int(processing_rate), lane_data["queue_length"])
                
                if processed > 0:
                    # Calculate wait time for processed passengers
                    # Simple model: wait time = queue length / processing rate (in minutes)
                    wait_time = (lane_data["queue_length"] / processing_rate) * 60.0  # in seconds
                    
                    # Update statistics
                    lane_data["processed"] += processed
                    lane_data["queue_length"] -= processed
                    
                    total_wait_time += wait_time * processed
                    max_wait_time = max(max_wait_time, wait_time)
                    
                    lane_data["average_wait_time"] = \
                        (lane_data["average_wait_time"] * (lane_data["processed"] - processed) + \
                         wait_time * processed) / lane_data["processed"]
                    
                    lane_data["max_wait_time"] = max(lane_data["max_wait_time"], wait_time)
        
        # Calculate final statistics
        processed_passengers = sum(lane_data["processed"] for lane_data in simulation_data["lane_data"].values())
        
        if processed_passengers > 0:
            simulation_data["average_wait_time"] = total_wait_time / processed_passengers
        
        simulation_data["max_wait_time"] = max_wait_time
        simulation_data["total_passengers"] = total_passengers
        simulation_data["processed_passengers"] = processed_passengers
        simulation_data["remaining_in_queue"] = total_passengers - processed_passengers
        
        return simulation_data