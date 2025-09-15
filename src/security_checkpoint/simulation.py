from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime, timedelta
import random
import uuid
import time
import threading

from .security_checkpoint_manager import SecurityCheckpointManager
from .queue_management import QueueManager, PassengerQueue
from .security_event import SecurityEvent


class PassengerProfile:
    """Profile for a simulated passenger."""
    
    def __init__(self, passenger_id: str = None, risk_level: str = "low"):
        """Initialize a passenger profile.
        
        Args:
            passenger_id: Unique ID for the passenger (optional)
            risk_level: Risk level (low, medium, high)
        """
        self.passenger_id = passenger_id or str(uuid.uuid4())
        self.risk_level = risk_level
        self.has_prohibited_items = False
        self.processing_time = 0
        self.queue_entry_time = None
        self.screening_start_time = None
        self.screening_end_time = None
        self.lane_id = None
        
        # Set random attributes based on risk level
        self._generate_attributes()
    
    def _generate_attributes(self) -> None:
        """Generate random attributes based on risk level."""
        # Probability of having prohibited items
        if self.risk_level == "low":
            self.has_prohibited_items = random.random() < 0.02  # 2% chance
            self.processing_time = random.randint(15, 45)  # 15-45 seconds
        elif self.risk_level == "medium":
            self.has_prohibited_items = random.random() < 0.10  # 10% chance
            self.processing_time = random.randint(30, 90)  # 30-90 seconds
        else:  # high
            self.has_prohibited_items = random.random() < 0.25  # 25% chance
            self.processing_time = random.randint(60, 180)  # 60-180 seconds


class CheckpointSimulation:
    """Simulation for security checkpoint operations."""
    
    def __init__(self, security_manager: SecurityCheckpointManager, 
                 queue_manager: QueueManager = None):
        """Initialize the checkpoint simulation.
        
        Args:
            security_manager: Security checkpoint manager
            queue_manager: Queue manager (optional)
        """
        self.security_manager = security_manager
        self.queue_manager = queue_manager
        self.simulations = {}
        self.stop_flags = {}
        self.current_simulation_id = None
        
    def start_simulation(self, duration_minutes: int = 60, passenger_rate: float = 10.0):
        """Start a simulation across all checkpoints.
        
        Args:
            duration_minutes: Duration of simulation in minutes
            passenger_rate: Average number of passengers arriving per minute
        """
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        if not checkpoints:
            return {"error": "No checkpoints available for simulation"}
        
        results = {}
        for checkpoint in checkpoints:
            # Simulate each checkpoint
            result = self.simulate_checkpoint(
                checkpoint.checkpoint_id,
                duration_minutes=duration_minutes,
                arrival_rate=passenger_rate,
                real_time=True
            )
            results[checkpoint.checkpoint_id] = result
            
            # Store the simulation ID of the first checkpoint as the current simulation
            if self.current_simulation_id is None and "simulation_id" in result:
                self.current_simulation_id = result["simulation_id"]
        
        return results
        
    def stop_simulation(self):
        """Stop all running simulations."""
        for simulation_id in list(self.simulations.keys()):
            self.stop_flags[simulation_id] = True
        
        return {"status": "stopping", "message": "Stopping all simulations"}
    
    def create_passenger_batch(self, count: int, 
                             risk_distribution: Dict[str, float] = None) -> List[PassengerProfile]:
        """Create a batch of passenger profiles.
        
        Args:
            count: Number of passengers to create
            risk_distribution: Distribution of risk levels (e.g., {"low": 0.8, "medium": 0.15, "high": 0.05})
            
        Returns:
            List of passenger profiles
        """
        if risk_distribution is None:
            risk_distribution = {"low": 0.8, "medium": 0.15, "high": 0.05}
        
        # Validate risk distribution
        total = sum(risk_distribution.values())
        if abs(total - 1.0) > 0.001:  # Allow small floating point error
            risk_distribution = {k: v / total for k, v in risk_distribution.items()}
        
        passengers = []
        for _ in range(count):
            # Determine risk level based on distribution
            rand = random.random()
            cumulative = 0
            selected_risk = "low"  # Default
            
            for risk, probability in risk_distribution.items():
                cumulative += probability
                if rand <= cumulative:
                    selected_risk = risk
                    break
            
            # Create passenger with selected risk
            passenger = PassengerProfile(risk_level=selected_risk)
            passengers.append(passenger)
        
        return passengers
    
    def simulate_checkpoint(self, checkpoint_id: str, 
                          duration_minutes: int = 60,
                          arrival_rate: float = 1.0,
                          risk_distribution: Dict[str, float] = None,
                          real_time: bool = False) -> Dict[str, Any]:
        """Simulate passenger flow through a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to simulate
            duration_minutes: Duration of simulation in minutes
            arrival_rate: Average number of passengers arriving per minute
            risk_distribution: Distribution of risk levels
            real_time: Whether to run in real-time or accelerated
            
        Returns:
            Simulation results
        """
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        open_lanes = [lane for lane in lanes if lane.status == "open"]
        
        if not open_lanes:
            return {"error": "No open lanes at checkpoint"}
        
        # Initialize simulation data
        simulation_id = str(uuid.uuid4())
        start_time = datetime.now()
        end_time = start_time + timedelta(minutes=duration_minutes)
        
        simulation_data = {
            "simulation_id": simulation_id,
            "checkpoint_id": checkpoint_id,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "arrival_rate": arrival_rate,
            "risk_distribution": risk_distribution or {"low": 0.8, "medium": 0.15, "high": 0.05},
            "passengers": [],
            "events": [],
            "statistics": {
                "total_passengers": 0,
                "processed_passengers": 0,
                "prohibited_items_found": 0,
                "secondary_screenings": 0,
                "average_wait_time": 0,
                "average_processing_time": 0,
                "max_queue_length": 0
            },
            "status": "running"
        }
        
        self.simulations[simulation_id] = simulation_data
        self.stop_flags[simulation_id] = False
        
        # Start simulation in a separate thread if real-time
        if real_time:
            thread = threading.Thread(
                target=self._run_simulation_real_time,
                args=(simulation_id, checkpoint_id, duration_minutes, arrival_rate, risk_distribution)
            )
            thread.daemon = True
            thread.start()
            
            return {
                "simulation_id": simulation_id,
                "message": f"Real-time simulation started for checkpoint {checkpoint_id}",
                "status": "running"
            }
        else:
            # Run simulation immediately
            return self._run_simulation_accelerated(
                simulation_id, checkpoint_id, duration_minutes, arrival_rate, risk_distribution
            )
    
    def _run_simulation_real_time(self, simulation_id: str, checkpoint_id: str,
                               duration_minutes: int, arrival_rate: float,
                               risk_distribution: Dict[str, float] = None) -> None:
        """Run a real-time simulation.
        
        Args:
            simulation_id: ID of the simulation
            checkpoint_id: ID of the checkpoint
            duration_minutes: Duration in minutes
            arrival_rate: Passengers per minute
            risk_distribution: Risk level distribution
        """
        try:
            # Get simulation data
            simulation_data = self.simulations[simulation_id]
            
            # Get checkpoint and lanes
            checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
            lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
            open_lanes = [lane for lane in lanes if lane.status == "open"]
            
            # Initialize queue if queue manager is available
            if self.queue_manager:
                for lane in open_lanes:
                    self.queue_manager.initialize_lane_queue(lane.id)
            
            # Calculate passenger arrivals
            total_passengers = int(duration_minutes * arrival_rate)
            simulation_data["statistics"]["total_passengers"] = total_passengers
            
            # Create all passengers
            all_passengers = self.create_passenger_batch(total_passengers, risk_distribution)
            
            # Distribute passenger arrivals over the simulation time
            start_time = datetime.now()
            end_time = start_time + timedelta(minutes=duration_minutes)
            
            # Calculate arrival times
            arrival_times = []
            for _ in range(total_passengers):
                # Random arrival time within the simulation period
                arrival_offset = random.uniform(0, duration_minutes * 60)  # in seconds
                arrival_times.append(arrival_offset)
            
            arrival_times.sort()
            
            # Assign arrival times to passengers
            for i, passenger in enumerate(all_passengers):
                if i < len(arrival_times):
                    passenger.arrival_offset = arrival_times[i]
            
            # Process passengers in real-time
            simulation_start = time.time()
            current_passenger_index = 0
            
            while (time.time() - simulation_start < duration_minutes * 60 and 
                  current_passenger_index < len(all_passengers) and 
                  not self.stop_flags[simulation_id]):
                
                # Check if it's time for the next passenger to arrive
                elapsed_seconds = time.time() - simulation_start
                
                while (current_passenger_index < len(all_passengers) and 
                      all_passengers[current_passenger_index].arrival_offset <= elapsed_seconds):
                    
                    # Process this passenger's arrival
                    passenger = all_passengers[current_passenger_index]
                    self._process_passenger_arrival(passenger, checkpoint_id, open_lanes, simulation_data)
                    current_passenger_index += 1
                
                # Process ongoing screenings
                self._process_ongoing_screenings(simulation_data)
                
                # Sleep briefly to avoid high CPU usage
                time.sleep(0.1)
            
            # Finish any remaining passengers in the queue
            while simulation_data["statistics"]["processed_passengers"] < current_passenger_index:
                self._process_ongoing_screenings(simulation_data)
                time.sleep(0.1)
            
            # Update final statistics
            self._update_simulation_statistics(simulation_data)
            
            # Mark simulation as complete
            simulation_data["status"] = "completed"
            simulation_data["end_time"] = datetime.now().isoformat()
            
        except Exception as e:
            # Mark simulation as failed
            if simulation_id in self.simulations:
                self.simulations[simulation_id]["status"] = "failed"
                self.simulations[simulation_id]["error"] = str(e)
    
    def _run_simulation_accelerated(self, simulation_id: str, checkpoint_id: str,
                                 duration_minutes: int, arrival_rate: float,
                                 risk_distribution: Dict[str, float] = None) -> Dict[str, Any]:
        """Run an accelerated simulation.
        
        Args:
            simulation_id: ID of the simulation
            checkpoint_id: ID of the checkpoint
            duration_minutes: Duration in minutes
            arrival_rate: Passengers per minute
            risk_distribution: Risk level distribution
            
        Returns:
            Simulation results
        """
        try:
            # Get simulation data
            simulation_data = self.simulations[simulation_id]
            
            # Get checkpoint and lanes
            checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
            lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
            open_lanes = [lane for lane in lanes if lane.status == "open"]
            
            # Calculate passenger arrivals
            total_passengers = int(duration_minutes * arrival_rate)
            simulation_data["statistics"]["total_passengers"] = total_passengers
            
            # Create all passengers
            all_passengers = self.create_passenger_batch(total_passengers, risk_distribution)
            
            # Distribute passenger arrivals over the simulation time
            start_time = datetime.now()
            simulation_minutes = []
            
            # Create minute-by-minute simulation
            for minute in range(duration_minutes):
                # Calculate passengers arriving this minute
                # Use Poisson distribution for more realistic arrivals
                passengers_this_minute = random.randint(
                    max(0, int(arrival_rate - arrival_rate/2)),
                    int(arrival_rate + arrival_rate/2)
                )
                
                # Get passengers for this minute
                if all_passengers:
                    minute_passengers = all_passengers[:passengers_this_minute]
                    all_passengers = all_passengers[passengers_this_minute:]
                else:
                    minute_passengers = []
                
                simulation_minutes.append({
                    "minute": minute,
                    "timestamp": (start_time + timedelta(minutes=minute)).isoformat(),
                    "arriving_passengers": len(minute_passengers),
                    "passengers": minute_passengers
                })
            
            # Process each minute
            lane_queues = {lane.id: [] for lane in open_lanes}
            lane_processing = {lane.id: None for lane in open_lanes}
            lane_processing_end_times = {lane.id: None for lane in open_lanes}
            
            for minute_data in simulation_minutes:
                minute = minute_data["minute"]
                minute_timestamp = datetime.fromisoformat(minute_data["timestamp"])
                
                # Process new arrivals
                for passenger in minute_data["passengers"]:
                    # Assign to shortest queue
                    shortest_queue_lane = min(open_lanes, key=lambda lane: len(lane_queues[lane.id]))
                    lane_queues[shortest_queue_lane.id].append(passenger)
                    
                    # Record queue entry
                    passenger.queue_entry_time = minute_timestamp
                    passenger.lane_id = shortest_queue_lane.id
                    
                    # Create queue entry event
                    event = SecurityEvent(
                        event_type="PASSENGER_ENTERED_QUEUE",
                        checkpoint_id=checkpoint_id,
                        lane_id=shortest_queue_lane.id,
                        timestamp=minute_timestamp,
                        details={
                            "passenger_id": passenger.passenger_id,
                            "risk_level": passenger.risk_level
                        }
                    )
                    simulation_data["events"].append(event)
                    
                    # Update max queue length statistic
                    queue_length = len(lane_queues[shortest_queue_lane.id])
                    if queue_length > simulation_data["statistics"]["max_queue_length"]:
                        simulation_data["statistics"]["max_queue_length"] = queue_length
                
                # Process each lane
                for lane in open_lanes:
                    # Check if current processing is complete
                    if lane_processing[lane.id] and lane_processing_end_times[lane.id] <= minute:
                        passenger = lane_processing[lane.id]
                        
                        # Record screening end time
                        passenger.screening_end_time = minute_timestamp
                        
                        # Create screening complete event
                        event = SecurityEvent(
                            event_type="PASSENGER_SCREENED",
                            checkpoint_id=checkpoint_id,
                            lane_id=lane.id,
                            timestamp=minute_timestamp,
                            details={
                                "passenger_id": passenger.passenger_id,
                                "risk_level": passenger.risk_level,
                                "processing_time": passenger.processing_time,
                                "wait_time": (passenger.screening_start_time - passenger.queue_entry_time).total_seconds()
                            }
                        )
                        simulation_data["events"].append(event)
                        
                        # Check for prohibited items
                        if passenger.has_prohibited_items:
                            # Create prohibited item event
                            event = SecurityEvent(
                                event_type="PROHIBITED_ITEM_FOUND",
                                checkpoint_id=checkpoint_id,
                                lane_id=lane.id,
                                timestamp=minute_timestamp,
                                details={
                                    "passenger_id": passenger.passenger_id,
                                    "risk_level": passenger.risk_level
                                }
                            )
                            simulation_data["events"].append(event)
                            
                            # Update statistics
                            simulation_data["statistics"]["prohibited_items_found"] += 1
                        
                        # Add passenger to processed list
                        simulation_data["passengers"].append({
                            "passenger_id": passenger.passenger_id,
                            "risk_level": passenger.risk_level,
                            "has_prohibited_items": passenger.has_prohibited_items,
                            "queue_entry_time": passenger.queue_entry_time.isoformat(),
                            "screening_start_time": passenger.screening_start_time.isoformat(),
                            "screening_end_time": passenger.screening_end_time.isoformat(),
                            "wait_time": (passenger.screening_start_time - passenger.queue_entry_time).total_seconds(),
                            "processing_time": passenger.processing_time,
                            "lane_id": lane.id
                        })
                        
                        # Update statistics
                        simulation_data["statistics"]["processed_passengers"] += 1
                        
                        # Clear processing
                        lane_processing[lane.id] = None
                        lane_processing_end_times[lane.id] = None
                    
                    # Start processing next passenger if lane is free
                    if lane_processing[lane.id] is None and lane_queues[lane.id]:
                        # Get next passenger from queue
                        passenger = lane_queues[lane.id].pop(0)
                        
                        # Record screening start time
                        passenger.screening_start_time = minute_timestamp
                        
                        # Create queue exit event
                        event = SecurityEvent(
                            event_type="PASSENGER_EXITED_QUEUE",
                            checkpoint_id=checkpoint_id,
                            lane_id=lane.id,
                            timestamp=minute_timestamp,
                            details={
                                "passenger_id": passenger.passenger_id,
                                "risk_level": passenger.risk_level,
                                "wait_time": (minute_timestamp - passenger.queue_entry_time).total_seconds()
                            }
                        )
                        simulation_data["events"].append(event)
                        
                        # Create screening start event
                        event = SecurityEvent(
                            event_type="PASSENGER_SCREENING_STARTED",
                            checkpoint_id=checkpoint_id,
                            lane_id=lane.id,
                            timestamp=minute_timestamp,
                            details={
                                "passenger_id": passenger.passenger_id,
                                "risk_level": passenger.risk_level
                            }
                        )
                        simulation_data["events"].append(event)
                        
                        # Set processing
                        lane_processing[lane.id] = passenger
                        processing_minutes = passenger.processing_time // 60 + 1  # Convert seconds to minutes, minimum 1
                        lane_processing_end_times[lane.id] = minute + processing_minutes
            
            # Process any remaining passengers in lanes
            final_minute = duration_minutes
            final_timestamp = start_time + timedelta(minutes=final_minute)
            
            for lane in open_lanes:
                if lane_processing[lane.id]:
                    passenger = lane_processing[lane.id]
                    
                    # Record screening end time
                    passenger.screening_end_time = final_timestamp
                    
                    # Create screening complete event
                    event = SecurityEvent(
                        event_type="PASSENGER_SCREENED",
                        checkpoint_id=checkpoint_id,
                        lane_id=lane.id,
                        timestamp=final_timestamp,
                        details={
                            "passenger_id": passenger.passenger_id,
                            "risk_level": passenger.risk_level,
                            "processing_time": passenger.processing_time,
                            "wait_time": (passenger.screening_start_time - passenger.queue_entry_time).total_seconds()
                        }
                    )
                    simulation_data["events"].append(event)
                    
                    # Check for prohibited items
                    if passenger.has_prohibited_items:
                        # Create prohibited item event
                        event = SecurityEvent(
                            event_type="PROHIBITED_ITEM_FOUND",
                            checkpoint_id=checkpoint_id,
                            lane_id=lane.id,
                            timestamp=final_timestamp,
                            details={
                                "passenger_id": passenger.passenger_id,
                                "risk_level": passenger.risk_level
                            }
                        )
                        simulation_data["events"].append(event)
                        
                        # Update statistics
                        simulation_data["statistics"]["prohibited_items_found"] += 1
                    
                    # Add passenger to processed list
                    simulation_data["passengers"].append({
                        "passenger_id": passenger.passenger_id,
                        "risk_level": passenger.risk_level,
                        "has_prohibited_items": passenger.has_prohibited_items,
                        "queue_entry_time": passenger.queue_entry_time.isoformat(),
                        "screening_start_time": passenger.screening_start_time.isoformat(),
                        "screening_end_time": passenger.screening_end_time.isoformat(),
                        "wait_time": (passenger.screening_start_time - passenger.queue_entry_time).total_seconds(),
                        "processing_time": passenger.processing_time,
                        "lane_id": lane.id
                    })
                    
                    # Update statistics
                    simulation_data["statistics"]["processed_passengers"] += 1
            
            # Update final statistics
            self._update_simulation_statistics(simulation_data)
            
            # Mark simulation as complete
            simulation_data["status"] = "completed"
            simulation_data["end_time"] = datetime.now().isoformat()
            
            return simulation_data
            
        except Exception as e:
            # Mark simulation as failed
            if simulation_id in self.simulations:
                self.simulations[simulation_id]["status"] = "failed"
                self.simulations[simulation_id]["error"] = str(e)
            
            return {
                "simulation_id": simulation_id,
                "status": "failed",
                "error": str(e)
            }
    
    def _process_passenger_arrival(self, passenger: PassengerProfile, 
                                checkpoint_id: str,
                                open_lanes: List[Any],
                                simulation_data: Dict[str, Any]) -> None:
        """Process a passenger arrival.
        
        Args:
            passenger: Passenger profile
            checkpoint_id: Checkpoint ID
            open_lanes: List of open lanes
            simulation_data: Simulation data
        """
        # Assign to shortest queue
        if self.queue_manager:
            # Use queue manager to find shortest queue
            lane_id = self.queue_manager.get_shortest_queue_lane(checkpoint_id)
            if not lane_id and open_lanes:
                lane_id = open_lanes[0].id
        else:
            # Simple round-robin assignment
            lane_index = simulation_data["statistics"]["total_passengers"] % len(open_lanes)
            lane_id = open_lanes[lane_index].id
        
        if not lane_id:
            return
        
        # Record queue entry time and lane
        passenger.queue_entry_time = datetime.now()
        passenger.lane_id = lane_id
        
        # Add to queue manager if available
        if self.queue_manager:
            self.queue_manager.add_passenger_to_queue(lane_id, passenger.passenger_id)
        
        # Create queue entry event
        event = SecurityEvent(
            event_type="PASSENGER_ENTERED_QUEUE",
            checkpoint_id=checkpoint_id,
            lane_id=lane_id,
            timestamp=passenger.queue_entry_time,
            details={
                "passenger_id": passenger.passenger_id,
                "risk_level": passenger.risk_level
            }
        )
        simulation_data["events"].append(event)
    
    def _process_ongoing_screenings(self, simulation_data: Dict[str, Any]) -> None:
        """Process ongoing screenings.
        
        Args:
            simulation_data: Simulation data
        """
        # This would be implemented for real-time simulation
        # For now, it's a placeholder
        pass
    
    def _update_simulation_statistics(self, simulation_data: Dict[str, Any]) -> None:
        """Update simulation statistics.
        
        Args:
            simulation_data: Simulation data
        """
        # Calculate average wait time
        wait_times = []
        processing_times = []
        
        for passenger in simulation_data["passengers"]:
            if "wait_time" in passenger:
                wait_times.append(passenger["wait_time"])
            
            if "processing_time" in passenger:
                processing_times.append(passenger["processing_time"])
        
        if wait_times:
            simulation_data["statistics"]["average_wait_time"] = sum(wait_times) / len(wait_times)
        
        if processing_times:
            simulation_data["statistics"]["average_processing_time"] = sum(processing_times) / len(processing_times)
    
    def stop_simulation(self, simulation_id: str) -> Dict[str, Any]:
        """Stop a running simulation.
        
        Args:
            simulation_id: ID of the simulation to stop
            
        Returns:
            Status message
        """
        if simulation_id not in self.simulations:
            return {"error": "Simulation not found"}
        
        # Set stop flag
        self.stop_flags[simulation_id] = True
        
        # Wait for simulation to stop
        max_wait = 5  # seconds
        start_time = time.time()
        
        while (time.time() - start_time < max_wait and 
              self.simulations[simulation_id]["status"] == "running"):
            time.sleep(0.1)
        
        # Update status
        if self.simulations[simulation_id]["status"] == "running":
            self.simulations[simulation_id]["status"] = "stopped"
            self.simulations[simulation_id]["end_time"] = datetime.now().isoformat()
        
        return {
            "simulation_id": simulation_id,
            "status": self.simulations[simulation_id]["status"],
            "message": f"Simulation {simulation_id} stopped"
        }
    
    def get_simulation_status(self, simulation_id: str) -> Dict[str, Any]:
        """Get the status of a simulation.
        
        Args:
            simulation_id: ID of the simulation
            
        Returns:
            Simulation status
        """
        if simulation_id not in self.simulations:
            return {"error": "Simulation not found"}
        
        # Return basic status
        return {
            "simulation_id": simulation_id,
            "status": self.simulations[simulation_id]["status"],
            "start_time": self.simulations[simulation_id]["start_time"],
            "end_time": self.simulations[simulation_id]["end_time"] 
                if "end_time" in self.simulations[simulation_id] else None,
            "statistics": self.simulations[simulation_id]["statistics"]
        }
    
    def get_simulation_results(self, simulation_id: str) -> Dict[str, Any]:
        """Get the full results of a completed simulation.
        
        Args:
            simulation_id: ID of the simulation
            
        Returns:
            Simulation results
        """
        if simulation_id not in self.simulations:
            return {"error": "Simulation not found"}
        
        if self.simulations[simulation_id]["status"] not in ["completed", "stopped"]:
            return {
                "simulation_id": simulation_id,
                "status": self.simulations[simulation_id]["status"],
                "message": "Simulation not yet completed"
            }
        
        # Return full results
        return self.simulations[simulation_id]
    
    def clear_simulation(self, simulation_id: str) -> Dict[str, Any]:
        """Clear a simulation from memory.
        
        Args:
            simulation_id: ID of the simulation
            
        Returns:
            Status message
        """
        if simulation_id not in self.simulations:
            return {"error": "Simulation not found"}
        
        # Stop if running
        if self.simulations[simulation_id]["status"] == "running":
            self.stop_simulation(simulation_id)
        
        # Remove from memory
        del self.simulations[simulation_id]
        if simulation_id in self.stop_flags:
            del self.stop_flags[simulation_id]
        
        return {
            "simulation_id": simulation_id,
            "message": f"Simulation {simulation_id} cleared"
        }