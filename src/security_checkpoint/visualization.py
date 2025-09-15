from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime, timedelta
import json
import os
import uuid

from .security_checkpoint_manager import SecurityCheckpointManager
from .security_analytics import SecurityAnalytics
from .queue_management import QueueManager, QueueStatus


class CheckpointVisualization:
    """Visualization for security checkpoint operations."""
    
    def __init__(self, security_manager: SecurityCheckpointManager, 
                 queue_manager: QueueManager = None,
                 security_analytics: SecurityAnalytics = None):
        """Initialize the checkpoint visualization.
        
        Args:
            security_manager: Security checkpoint manager
            queue_manager: Queue manager (optional)
            security_analytics: Security analytics (optional)
        """
        self.security_manager = security_manager
        self.queue_manager = queue_manager
        self.security_analytics = security_analytics
        self.data_directory = None
    
    def set_data_directory(self, directory: str) -> None:
        """Set the directory for storing visualization data.
        
        Args:
            directory: Directory path
        """
        self.data_directory = directory
        
        # Create directory if it doesn't exist
        if not os.path.exists(self.data_directory):
            os.makedirs(self.data_directory)
    
    def generate_checkpoint_layout(self, checkpoint_id: str) -> Dict[str, Any]:
        """Generate a layout representation of a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            Layout data
        """
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        
        # Get equipment for the checkpoint
        equipment = self.security_manager.get_equipment_by_checkpoint(checkpoint_id)
        
        # Get officers for the checkpoint
        officers = self.security_manager.get_officers_by_checkpoint(checkpoint_id)
        
        # Get queue data if available
        queue_data = None
        if self.queue_manager:
            queue_data = self.queue_manager.get_checkpoint_queue_status(checkpoint_id)
        
        # Create layout data
        layout = {
            "checkpoint": {
                "id": checkpoint.id,
                "name": checkpoint.name,
                "location": checkpoint.location,
                "terminal": checkpoint.terminal,
                "status": checkpoint.status,
                "dimensions": {
                    "width": checkpoint.width if hasattr(checkpoint, 'width') else 20,
                    "length": checkpoint.length if hasattr(checkpoint, 'length') else 30
                }
            },
            "lanes": [],
            "equipment": [],
            "officers": [],
            "queue_data": queue_data
        }
        
        # Add lanes to layout
        for lane in lanes:
            lane_data = {
                "id": lane.id,
                "lane_number": lane.lane_number,
                "lane_type": lane.lane_type,
                "status": lane.status,
                "position": {
                    "x": lane.position_x if hasattr(lane, 'position_x') else 0,
                    "y": lane.position_y if hasattr(lane, 'position_y') else lane.lane_number * 3
                }
            }
            
            # Add queue data if available
            if queue_data and "lane_statuses" in queue_data and lane.id in queue_data["lane_statuses"]:
                lane_data["queue"] = queue_data["lane_statuses"][lane.id]
            
            layout["lanes"].append(lane_data)
        
        # Add equipment to layout
        for item in equipment:
            equipment_data = {
                "id": item.id,
                "equipment_type": item.equipment_type,
                "model": item.model,
                "status": item.status,
                "position": {
                    "x": item.position_x if hasattr(item, 'position_x') else 0,
                    "y": item.position_y if hasattr(item, 'position_y') else 0,
                    "lane_id": item.lane_id if hasattr(item, 'lane_id') else None
                }
            }
            layout["equipment"].append(equipment_data)
        
        # Add officers to layout
        for officer in officers:
            if officer.status == "on_duty":
                officer_data = {
                    "id": officer.id,
                    "name": f"{officer.first_name} {officer.last_name}",
                    "badge": officer.badge_number,
                    "role": officer.role,
                    "position": {
                        "lane_id": officer.assigned_lane_id if hasattr(officer, 'assigned_lane_id') else None,
                        "station": officer.station if hasattr(officer, 'station') else "entrance"
                    }
                }
                layout["officers"].append(officer_data)
        
        return layout
    
    def generate_checkpoint_status_visualization(self, checkpoint_id: str) -> Dict[str, Any]:
        """Generate a visualization of checkpoint status.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            Visualization data
        """
        # Get checkpoint layout
        layout = self.generate_checkpoint_layout(checkpoint_id)
        if "error" in layout:
            return layout
        
        # Get analytics data if available
        analytics_data = None
        if self.security_analytics:
            analytics_data = self.security_analytics.calculate_checkpoint_efficiency(checkpoint_id, "hour")
        
        # Create status visualization
        visualization = {
            "layout": layout,
            "timestamp": datetime.now().isoformat(),
            "analytics": analytics_data,
            "status_indicators": {}
        }
        
        # Add status indicators for lanes
        lane_indicators = {}
        for lane in layout["lanes"]:
            status_color = self._get_status_color(lane["status"])
            
            # Add queue status if available
            queue_status = None
            queue_color = "#808080"  # Default gray
            
            if "queue" in lane:
                queue_status = lane["queue"]["status"]
                queue_color = self._get_queue_status_color(queue_status)
            
            lane_indicators[lane["id"]] = {
                "lane_id": lane["id"],
                "lane_number": lane["lane_number"],
                "status": lane["status"],
                "status_color": status_color,
                "queue_status": queue_status,
                "queue_color": queue_color
            }
        
        visualization["status_indicators"]["lanes"] = lane_indicators
        
        # Add status indicators for equipment
        equipment_indicators = {}
        for item in layout["equipment"]:
            status_color = self._get_status_color(item["status"])
            
            equipment_indicators[item["id"]] = {
                "equipment_id": item["id"],
                "equipment_type": item["equipment_type"],
                "status": item["status"],
                "status_color": status_color
            }
        
        visualization["status_indicators"]["equipment"] = equipment_indicators
        
        # Add overall checkpoint status
        checkpoint_status = layout["checkpoint"]["status"]
        checkpoint_status_color = self._get_status_color(checkpoint_status)
        
        # Determine overall queue status if available
        overall_queue_status = None
        overall_queue_color = "#808080"  # Default gray
        
        if "queue_data" in layout and layout["queue_data"]:
            overall_queue_status = layout["queue_data"]["status"]
            overall_queue_color = self._get_queue_status_color(overall_queue_status)
        
        visualization["status_indicators"]["checkpoint"] = {
            "status": checkpoint_status,
            "status_color": checkpoint_status_color,
            "queue_status": overall_queue_status,
            "queue_color": overall_queue_color
        }
        
        # Save visualization if data directory is set
        if self.data_directory:
            vis_filename = f"checkpoint_{checkpoint_id}_visualization_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            vis_path = os.path.join(self.data_directory, vis_filename)
            
            with open(vis_path, "w") as f:
                json.dump(visualization, f, indent=2)
            
            # Also save as latest
            latest_path = os.path.join(self.data_directory, f"checkpoint_{checkpoint_id}_visualization_latest.json")
            with open(latest_path, "w") as f:
                json.dump(visualization, f, indent=2)
        
        return visualization
    
    def generate_passenger_flow_visualization(self, checkpoint_id: str, 
                                           time_period: str = "hour") -> Dict[str, Any]:
        """Generate a visualization of passenger flow through a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            time_period: Time period for visualization (hour, day, week)
            
        Returns:
            Visualization data
        """
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "hour":
            start_time = end_time - timedelta(hours=1)
            interval = "minute"
            format_str = "%H:%M"
        elif time_period == "day":
            start_time = end_time - timedelta(days=1)
            interval = "hour"
            format_str = "%H:00"
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
            interval = "day"
            format_str = "%a"
        else:
            return {"error": "Invalid time period"}
        
        # Get events for the checkpoint in the time range
        events = self.security_manager.get_events_by_checkpoint(
            checkpoint_id, start_time=start_time, end_time=end_time
        )
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        
        # Create time series data
        time_series = {}
        
        if interval == "minute":
            # Group by minute
            for minute in range(60):
                time_point = start_time + timedelta(minutes=minute)
                time_key = time_point.strftime(format_str)
                
                # Count events in this minute
                minute_events = [event for event in events 
                               if event.timestamp.hour == time_point.hour and 
                               event.timestamp.minute == time_point.minute]
                
                time_series[time_key] = self._count_events_by_type(minute_events)
        
        elif interval == "hour":
            # Group by hour
            for hour in range(24):
                time_point = start_time.replace(hour=hour, minute=0, second=0, microsecond=0)
                if time_point < start_time:
                    time_point += timedelta(days=1)
                if time_point > end_time:
                    break
                    
                time_key = time_point.strftime(format_str)
                
                # Count events in this hour
                hour_events = [event for event in events 
                             if event.timestamp.hour == hour and 
                             event.timestamp.date() == time_point.date()]
                
                time_series[time_key] = self._count_events_by_type(hour_events)
        
        elif interval == "day":
            # Group by day
            current_date = start_time.date()
            while current_date <= end_time.date():
                time_key = current_date.strftime(format_str)
                
                # Count events on this day
                day_events = [event for event in events 
                            if event.timestamp.date() == current_date]
                
                time_series[time_key] = self._count_events_by_type(day_events)
                
                current_date += timedelta(days=1)
        
        # Create lane-specific data
        lane_data = {}
        for lane in lanes:
            lane_events = [event for event in events if event.lane_id == lane.id]
            
            lane_data[lane.id] = {
                "lane_id": lane.id,
                "lane_number": lane.lane_number,
                "lane_type": lane.lane_type,
                "total_passengers": sum(1 for event in lane_events 
                                     if hasattr(event, 'event_type') and 
                                     event.event_type == "PASSENGER_SCREENED"),
                "total_alarms": sum(1 for event in lane_events 
                                  if hasattr(event, 'event_type') and 
                                  event.event_type == "ALARM_TRIGGERED")
            }
        
        # Create visualization
        visualization = {
            "checkpoint_id": checkpoint_id,
            "checkpoint_name": checkpoint.name,
            "time_period": time_period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "interval": interval,
            "time_series": time_series,
            "lane_data": lane_data,
            "total_passengers": sum(data["passengers_screened"] for data in time_series.values() if "passengers_screened" in data),
            "total_alarms": sum(data["alarms_triggered"] for data in time_series.values() if "alarms_triggered" in data),
            "timestamp": datetime.now().isoformat()
        }
        
        # Save visualization if data directory is set
        if self.data_directory:
            vis_filename = f"checkpoint_{checkpoint_id}_flow_{time_period}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            vis_path = os.path.join(self.data_directory, vis_filename)
            
            with open(vis_path, "w") as f:
                json.dump(visualization, f, indent=2)
        
        return visualization
    
    def generate_wait_time_visualization(self, checkpoint_id: str,
                                       time_period: str = "hour") -> Dict[str, Any]:
        """Generate a visualization of wait times at a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            time_period: Time period for visualization (hour, day, week)
            
        Returns:
            Visualization data
        """
        # Check if queue manager is available
        if not self.queue_manager:
            return {"error": "Queue manager not available"}
        
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Get current queue status
        queue_status = self.queue_manager.get_checkpoint_queue_status(checkpoint_id)
        
        # Get wait time predictions
        predictions = self.queue_manager.predict_wait_times(checkpoint_id, time_periods=6)
        
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "hour":
            start_time = end_time - timedelta(hours=1)
        elif time_period == "day":
            start_time = end_time - timedelta(days=1)
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
        else:
            return {"error": "Invalid time period"}
        
        # Get events with wait time data
        events = self.security_manager.get_events_by_checkpoint(
            checkpoint_id, start_time=start_time, end_time=end_time,
            event_types=["PASSENGER_EXITED_QUEUE"]
        )
        
        # Extract wait times from events
        wait_time_data = []
        for event in events:
            if hasattr(event, 'wait_time') and event.wait_time is not None:
                wait_time_data.append({
                    "timestamp": event.timestamp.isoformat(),
                    "wait_time": event.wait_time,
                    "lane_id": event.lane_id if hasattr(event, 'lane_id') else None
                })
        
        # Create visualization
        visualization = {
            "checkpoint_id": checkpoint_id,
            "checkpoint_name": checkpoint.name,
            "time_period": time_period,
            "current_status": queue_status,
            "wait_time_history": wait_time_data,
            "predictions": predictions.get("predictions", []),
            "timestamp": datetime.now().isoformat()
        }
        
        # Calculate statistics
        if wait_time_data:
            wait_times = [data["wait_time"] for data in wait_time_data]
            visualization["statistics"] = {
                "average_wait_time": sum(wait_times) / len(wait_times),
                "min_wait_time": min(wait_times),
                "max_wait_time": max(wait_times),
                "samples": len(wait_times)
            }
        
        # Save visualization if data directory is set
        if self.data_directory:
            vis_filename = f"checkpoint_{checkpoint_id}_wait_times_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            vis_path = os.path.join(self.data_directory, vis_filename)
            
            with open(vis_path, "w") as f:
                json.dump(visualization, f, indent=2)
        
        return visualization
    
    def generate_system_overview_visualization(self) -> Dict[str, Any]:
        """Generate a visualization of the entire security system.
        
        Returns:
            Visualization data
        """
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Create overview data
        overview = {
            "checkpoints": [],
            "total_lanes": 0,
            "open_lanes": 0,
            "total_officers": 0,
            "on_duty_officers": 0,
            "total_passengers_today": 0,
            "timestamp": datetime.now().isoformat()
        }
        
        # Get today's start time
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Process each checkpoint
        for checkpoint in checkpoints:
            # Get lanes for the checkpoint
            lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint.id)
            
            # Get officers for the checkpoint
            officers = self.security_manager.get_officers_by_checkpoint(checkpoint.id)
            
            # Get events for today
            events = self.security_manager.get_events_by_checkpoint(
                checkpoint.id, start_time=today_start, end_time=datetime.now()
            )
            
            # Count passengers screened today
            passengers_today = sum(1 for event in events 
                                 if hasattr(event, 'event_type') and 
                                 event.event_type == "PASSENGER_SCREENED")
            
            # Get queue status if available
            queue_status = None
            if self.queue_manager:
                queue_status = self.queue_manager.get_checkpoint_queue_status(checkpoint.id)
            
            # Create checkpoint data
            checkpoint_data = {
                "id": checkpoint.id,
                "name": checkpoint.name,
                "terminal": checkpoint.terminal,
                "status": checkpoint.status,
                "total_lanes": len(lanes),
                "open_lanes": sum(1 for lane in lanes if lane.status == "open"),
                "total_officers": len(officers),
                "on_duty_officers": sum(1 for officer in officers if officer.status == "on_duty"),
                "passengers_today": passengers_today
            }
            
            # Add queue data if available
            if queue_status:
                checkpoint_data["queue_status"] = queue_status["status"]
                checkpoint_data["total_in_queue"] = queue_status["total_passengers"]
                checkpoint_data["average_wait_time"] = queue_status["average_wait_time"]
            
            overview["checkpoints"].append(checkpoint_data)
            
            # Update totals
            overview["total_lanes"] += checkpoint_data["total_lanes"]
            overview["open_lanes"] += checkpoint_data["open_lanes"]
            overview["total_officers"] += checkpoint_data["total_officers"]
            overview["on_duty_officers"] += checkpoint_data["on_duty_officers"]
            overview["total_passengers_today"] += passengers_today
        
        # Calculate system-wide statistics
        if self.security_analytics:
            system_performance = self.security_analytics.calculate_system_performance("day")
            if "error" not in system_performance:
                overview["system_performance"] = system_performance
        
        # Save visualization if data directory is set
        if self.data_directory:
            vis_filename = f"security_system_overview_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            vis_path = os.path.join(self.data_directory, vis_filename)
            
            with open(vis_path, "w") as f:
                json.dump(overview, f, indent=2)
            
            # Also save as latest
            latest_path = os.path.join(self.data_directory, "security_system_overview_latest.json")
            with open(latest_path, "w") as f:
                json.dump(overview, f, indent=2)
        
        return overview
    
    def _count_events_by_type(self, events: List[Any]) -> Dict[str, int]:
        """Count events by type.
        
        Args:
            events: List of events
            
        Returns:
            Count of events by type
        """
        counts = {
            "passengers_entered": 0,
            "passengers_screened": 0,
            "alarms_triggered": 0,
            "secondary_screenings": 0,
            "prohibited_items": 0
        }
        
        for event in events:
            if not hasattr(event, 'event_type'):
                continue
                
            event_type = event.event_type
            if isinstance(event_type, str):
                event_type_str = event_type
            else:  # Enum
                event_type_str = event_type.name if hasattr(event_type, 'name') else str(event_type)
            
            if "PASSENGER_ENTERED" in event_type_str:
                counts["passengers_entered"] += 1
            elif "PASSENGER_SCREENED" in event_type_str:
                counts["passengers_screened"] += 1
            elif "ALARM_TRIGGERED" in event_type_str:
                counts["alarms_triggered"] += 1
            elif "SECONDARY_SCREENING" in event_type_str:
                counts["secondary_screenings"] += 1
            elif "PROHIBITED_ITEM" in event_type_str:
                counts["prohibited_items"] += 1
        
        return counts
    
    def _get_status_color(self, status: str) -> str:
        """Get color for a status.
        
        Args:
            status: Status string
            
        Returns:
            Color hex code
        """
        status_colors = {
            "open": "#4CAF50",  # Green
            "closed": "#F44336",  # Red
            "maintenance": "#FFC107",  # Amber
            "standby": "#2196F3",  # Blue
            "active": "#4CAF50",  # Green
            "inactive": "#F44336",  # Red
            "on_duty": "#4CAF50",  # Green
            "off_duty": "#F44336",  # Red
            "operational": "#4CAF50",  # Green
            "non_operational": "#F44336",  # Red
            "partial": "#FFC107"  # Amber
        }
        
        return status_colors.get(status.lower(), "#9E9E9E")  # Default to gray
    
    def _get_queue_status_color(self, status: str) -> str:
        """Get color for a queue status.
        
        Args:
            status: Queue status string
            
        Returns:
            Color hex code
        """
        queue_colors = {
            QueueStatus.NORMAL: "#4CAF50",  # Green
            QueueStatus.BUSY: "#2196F3",  # Blue
            QueueStatus.CONGESTED: "#FFC107",  # Amber
            QueueStatus.CRITICAL: "#F44336"  # Red
        }
        
        return queue_colors.get(status, "#9E9E9E")  # Default to gray