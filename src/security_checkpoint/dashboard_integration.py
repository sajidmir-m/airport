from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
import json

from .security_checkpoint_manager import SecurityCheckpointManager
from .security_analytics import SecurityAnalytics
from .queue_management import QueueManager
from .visualization import CheckpointVisualization


class SecurityDashboardIntegration:
    """Integration between security checkpoint system and dashboard."""
    
    def __init__(self, security_manager: SecurityCheckpointManager,
                 security_analytics: SecurityAnalytics = None,
                 queue_manager: QueueManager = None,
                 visualization: CheckpointVisualization = None):
        """Initialize the dashboard integration.
        
        Args:
            security_manager: Security checkpoint manager
            security_analytics: Security analytics (optional)
            queue_manager: Queue manager (optional)
            visualization: Checkpoint visualization (optional)
        """
        self.security_manager = security_manager
        self.security_analytics = security_analytics
        self.queue_manager = queue_manager
        self.visualization = visualization
    
    def get_security_overview_data(self) -> Dict[str, Any]:
        """Get overview data for security dashboard.
        
        Returns:
            Overview data for dashboard
        """
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Initialize overview data
        overview = {
            "total_checkpoints": len(checkpoints),
            "active_checkpoints": 0,
            "total_lanes": 0,
            "open_lanes": 0,
            "total_officers": 0,
            "on_duty_officers": 0,
            "checkpoint_status": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Process each checkpoint
        for checkpoint in checkpoints:
            # Get lanes for the checkpoint
            lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint.id)
            
            # Get officers for the checkpoint
            officers = self.security_manager.get_officers_by_checkpoint(checkpoint.id)
            
            # Get queue status if available
            queue_status = None
            if self.queue_manager:
                queue_status = self.queue_manager.get_checkpoint_queue_status(checkpoint.id)
            
            # Create checkpoint status
            checkpoint_status = {
                "id": checkpoint.id,
                "name": checkpoint.name,
                "terminal": checkpoint.terminal,
                "status": checkpoint.status,
                "total_lanes": len(lanes),
                "open_lanes": sum(1 for lane in lanes if lane.status == "open"),
                "total_officers": len(officers),
                "on_duty_officers": sum(1 for officer in officers if officer.status == "on_duty")
            }
            
            # Add queue data if available
            if queue_status:
                checkpoint_status["queue_status"] = queue_status["status"]
                checkpoint_status["total_in_queue"] = queue_status["total_passengers"]
                checkpoint_status["average_wait_time"] = queue_status["average_wait_time"]
            
            overview["checkpoint_status"].append(checkpoint_status)
            
            # Update totals
            if checkpoint.status in ["open", "active", "operational"]:
                overview["active_checkpoints"] += 1
            
            overview["total_lanes"] += checkpoint_status["total_lanes"]
            overview["open_lanes"] += checkpoint_status["open_lanes"]
            overview["total_officers"] += checkpoint_status["total_officers"]
            overview["on_duty_officers"] += checkpoint_status["on_duty_officers"]
        
        return overview
    
    def get_checkpoint_metrics(self, checkpoint_id: str) -> Dict[str, Any]:
        """Get metrics for a specific checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            Checkpoint metrics
        """
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Initialize metrics
        metrics = {
            "checkpoint_id": checkpoint_id,
            "checkpoint_name": checkpoint.name,
            "status": checkpoint.status,
            "timestamp": datetime.now().isoformat()
        }
        
        # Get queue metrics if available
        if self.queue_manager:
            queue_status = self.queue_manager.get_checkpoint_queue_status(checkpoint_id)
            if queue_status:
                metrics["queue"] = queue_status
        
        # Get analytics if available
        if self.security_analytics:
            # Get hourly efficiency
            hourly = self.security_analytics.calculate_checkpoint_efficiency(checkpoint_id, "hour")
            if "error" not in hourly:
                metrics["hourly_efficiency"] = hourly
            
            # Get daily efficiency
            daily = self.security_analytics.calculate_checkpoint_efficiency(checkpoint_id, "day")
            if "error" not in daily:
                metrics["daily_efficiency"] = daily
        
        # Get visualization if available
        if self.visualization:
            # Get checkpoint layout
            layout = self.visualization.generate_checkpoint_layout(checkpoint_id)
            if "error" not in layout:
                metrics["layout"] = layout
        
        return metrics
    
    def get_passenger_flow_data(self, time_period: str = "day") -> Dict[str, Any]:
        """Get passenger flow data across all checkpoints.
        
        Args:
            time_period: Time period (hour, day, week)
            
        Returns:
            Passenger flow data
        """
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "hour":
            start_time = end_time - timedelta(hours=1)
            interval = "minute"
        elif time_period == "day":
            start_time = end_time - timedelta(days=1)
            interval = "hour"
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
            interval = "day"
        else:
            return {"error": "Invalid time period"}
        
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Initialize flow data
        flow_data = {
            "time_period": time_period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "interval": interval,
            "checkpoints": {},
            "total_passengers": 0,
            "total_alarms": 0,
            "timestamp": datetime.now().isoformat()
        }
        
        # Process each checkpoint
        for checkpoint in checkpoints:
            # Get events for the checkpoint in the time range
            events = self.security_manager.get_events_by_checkpoint(
                checkpoint.id, start_time=start_time, end_time=end_time
            )
            
            # Count passengers and alarms
            passengers = sum(1 for event in events 
                           if hasattr(event, 'event_type') and 
                           event.event_type == "PASSENGER_SCREENED")
            
            alarms = sum(1 for event in events 
                        if hasattr(event, 'event_type') and 
                        event.event_type == "ALARM_TRIGGERED")
            
            # Add to checkpoint data
            flow_data["checkpoints"][checkpoint.id] = {
                "checkpoint_id": checkpoint.id,
                "checkpoint_name": checkpoint.name,
                "terminal": checkpoint.terminal,
                "passengers": passengers,
                "alarms": alarms
            }
            
            # Update totals
            flow_data["total_passengers"] += passengers
            flow_data["total_alarms"] += alarms
        
        return flow_data
    
    def get_wait_time_data(self) -> Dict[str, Any]:
        """Get wait time data across all checkpoints.
        
        Returns:
            Wait time data
        """
        # Check if queue manager is available
        if not self.queue_manager:
            return {"error": "Queue manager not available"}
        
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Initialize wait time data
        wait_time_data = {
            "checkpoints": {},
            "average_wait_time": 0,
            "max_wait_time": 0,
            "timestamp": datetime.now().isoformat()
        }
        
        # Process each checkpoint
        total_wait_time = 0
        total_checkpoints = 0
        
        for checkpoint in checkpoints:
            # Get queue status
            queue_status = self.queue_manager.get_checkpoint_queue_status(checkpoint.id)
            
            if queue_status and "average_wait_time" in queue_status:
                # Add to checkpoint data
                wait_time_data["checkpoints"][checkpoint.id] = {
                    "checkpoint_id": checkpoint.id,
                    "checkpoint_name": checkpoint.name,
                    "terminal": checkpoint.terminal,
                    "average_wait_time": queue_status["average_wait_time"],
                    "max_wait_time": queue_status["max_wait_time"] if "max_wait_time" in queue_status else 0,
                    "status": queue_status["status"]
                }
                
                # Update totals
                total_wait_time += queue_status["average_wait_time"]
                total_checkpoints += 1
                
                # Update max wait time
                if "max_wait_time" in queue_status and queue_status["max_wait_time"] > wait_time_data["max_wait_time"]:
                    wait_time_data["max_wait_time"] = queue_status["max_wait_time"]
        
        # Calculate overall average
        if total_checkpoints > 0:
            wait_time_data["average_wait_time"] = total_wait_time / total_checkpoints
        
        return wait_time_data
    
    def get_officer_performance_data(self) -> Dict[str, Any]:
        """Get officer performance data.
        
        Returns:
            Officer performance data
        """
        # Check if security analytics is available
        if not self.security_analytics:
            return {"error": "Security analytics not available"}
        
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Initialize performance data
        performance_data = {
            "officers": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Process each checkpoint
        for checkpoint in checkpoints:
            # Get officers for the checkpoint
            officers = self.security_manager.get_officers_by_checkpoint(checkpoint.id)
            
            for officer in officers:
                # Get officer performance
                officer_performance = self.security_analytics.calculate_officer_performance(officer.id)
                
                if "error" not in officer_performance:
                    # Add to officers data
                    performance_data["officers"].append({
                        "officer_id": officer.id,
                        "name": f"{officer.first_name} {officer.last_name}",
                        "badge_number": officer.badge_number,
                        "role": officer.role,
                        "checkpoint_id": checkpoint.id,
                        "checkpoint_name": checkpoint.name,
                        "performance": officer_performance
                    })
        
        return performance_data
    
    def get_security_alerts(self, count: int = 10) -> Dict[str, Any]:
        """Get recent security alerts.
        
        Args:
            count: Number of alerts to retrieve
            
        Returns:
            Security alerts
        """
        # Check if security analytics is available
        if not self.security_analytics:
            return {"error": "Security analytics not available"}
        
        # Get alerts
        alerts = self.security_analytics.get_security_alerts(count)
        
        return {
            "alerts": alerts,
            "count": len(alerts),
            "timestamp": datetime.now().isoformat()
        }
    
    def generate_dashboard_data(self) -> Dict[str, Any]:
        """Generate comprehensive data for dashboard.
        
        Returns:
            Dashboard data
        """
        # Get overview data
        overview = self.get_security_overview_data()
        
        # Get passenger flow data
        flow_data = self.get_passenger_flow_data("day")
        
        # Get wait time data
        wait_time_data = self.get_wait_time_data()
        
        # Get alerts
        alerts = self.get_security_alerts(5)
        
        # Combine data
        dashboard_data = {
            "overview": overview,
            "passenger_flow": flow_data,
            "wait_times": wait_time_data,
            "alerts": alerts.get("alerts", []),
            "timestamp": datetime.now().isoformat()
        }
        
        return dashboard_data