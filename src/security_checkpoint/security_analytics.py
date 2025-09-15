from typing import Dict, List, Any, Optional, Union, Tuple
from datetime import datetime, timedelta
import json
import os
import uuid

from .security_checkpoint_manager import SecurityCheckpointManager
from .security_event import SecurityEvent, SecurityEventType


class SecurityAnalytics:
    """Analytics for security checkpoint operations."""
    
    def __init__(self, security_manager: SecurityCheckpointManager, queue_manager=None):
        """Initialize the security analytics.
        
        Args:
            security_manager: Security checkpoint manager
            queue_manager: Queue manager (optional)
        """
        self.security_manager = security_manager
        self.queue_manager = queue_manager
        self.data_directory = None
        
        # Cache for analytics results
        self.analytics_cache = {}
        self.cache_timestamps = {}
    
    def set_data_directory(self, directory: str) -> None:
        """Set the directory for storing analytics data.
        
        Args:
            directory: Directory path
        """
        self.data_directory = directory
        
        # Create directory if it doesn't exist
        if not os.path.exists(self.data_directory):
            os.makedirs(self.data_directory)
    
    def calculate_checkpoint_efficiency(self, checkpoint_id: str, 
                                      time_period: str = "day") -> Dict[str, Any]:
        """Calculate efficiency metrics for a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            time_period: Time period for calculation (hour, day, week, month)
            
        Returns:
            Efficiency metrics
        """
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "hour":
            start_time = end_time - timedelta(hours=1)
        elif time_period == "day":
            start_time = end_time - timedelta(days=1)
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
        elif time_period == "month":
            start_time = end_time - timedelta(days=30)
        else:
            return {"error": "Invalid time period"}
        
        # Get events for the checkpoint in the time range
        events = self.security_manager.get_events_by_checkpoint(
            checkpoint_id, start_time=start_time, end_time=end_time
        )
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        
        # Calculate metrics
        total_passengers = sum(1 for event in events 
                             if event.event_type == SecurityEventType.PASSENGER_SCREENED)
        
        total_alarms = sum(1 for event in events 
                          if event.event_type == SecurityEventType.ALARM_TRIGGERED)
        
        total_secondary_screenings = sum(1 for event in events 
                                       if event.event_type == SecurityEventType.SECONDARY_SCREENING)
        
        # Calculate average processing time
        processing_times = []
        for lane_id in [lane.id for lane in lanes]:
            lane_events = [event for event in events if event.lane_id == lane_id]
            
            # Group events by passenger
            passenger_events = {}
            for event in lane_events:
                if event.passenger_id:
                    if event.passenger_id not in passenger_events:
                        passenger_events[event.passenger_id] = []
                    passenger_events[event.passenger_id].append(event)
            
            # Calculate processing time for each passenger
            for passenger_id, p_events in passenger_events.items():
                entry_events = [e for e in p_events 
                              if e.event_type == SecurityEventType.PASSENGER_ENTERED_LANE]
                exit_events = [e for e in p_events 
                             if e.event_type == SecurityEventType.PASSENGER_EXITED_LANE]
                
                if entry_events and exit_events:
                    entry_time = min(e.timestamp for e in entry_events)
                    exit_time = max(e.timestamp for e in exit_events)
                    processing_time = (exit_time - entry_time).total_seconds()
                    processing_times.append(processing_time)
        
        avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
        
        # Calculate lane utilization
        lane_utilization = {}
        for lane in lanes:
            lane_events = [event for event in events if event.lane_id == lane.id]
            
            # Calculate total time the lane was open
            open_events = [e for e in lane_events 
                         if e.event_type == SecurityEventType.LANE_OPENED]
            close_events = [e for e in lane_events 
                          if e.event_type == SecurityEventType.LANE_CLOSED]
            
            total_open_time = 0
            if open_events:
                for open_event in open_events:
                    # Find the next close event after this open event
                    next_close = None
                    for close_event in close_events:
                        if close_event.timestamp > open_event.timestamp:
                            if next_close is None or close_event.timestamp < next_close.timestamp:
                                next_close = close_event
                    
                    if next_close:
                        open_time = (next_close.timestamp - open_event.timestamp).total_seconds()
                    else:
                        # Lane is still open
                        open_time = (end_time - open_event.timestamp).total_seconds()
                    
                    total_open_time += open_time
            
            # Calculate utilization as percentage of time period
            total_period_seconds = (end_time - start_time).total_seconds()
            utilization = (total_open_time / total_period_seconds) if total_period_seconds > 0 else 0
            lane_utilization[lane.id] = utilization * 100  # Convert to percentage
        
        # Calculate average utilization across all lanes
        avg_lane_utilization = sum(lane_utilization.values()) / len(lane_utilization) if lane_utilization else 0
        
        # Calculate throughput (passengers per hour)
        period_hours = (end_time - start_time).total_seconds() / 3600
        throughput = total_passengers / period_hours if period_hours > 0 else 0
        
        # Calculate alarm rate
        alarm_rate = (total_alarms / total_passengers) if total_passengers > 0 else 0
        
        # Calculate secondary screening rate
        secondary_rate = (total_secondary_screenings / total_passengers) if total_passengers > 0 else 0
        
        return {
            "checkpoint_id": checkpoint_id,
            "checkpoint_name": checkpoint.name,
            "time_period": time_period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "total_passengers": total_passengers,
            "throughput": round(throughput, 2),
            "avg_processing_time": round(avg_processing_time, 2),
            "alarm_rate": round(alarm_rate * 100, 2),  # Convert to percentage
            "secondary_screening_rate": round(secondary_rate * 100, 2),  # Convert to percentage
            "avg_lane_utilization": round(avg_lane_utilization, 2),
            "lane_utilization": {lane_id: round(util, 2) for lane_id, util in lane_utilization.items()}
        }
    
    def calculate_officer_performance(self, officer_id: str,
                                    time_period: str = "day") -> Dict[str, Any]:
        """Calculate performance metrics for a security officer.
        
        Args:
            officer_id: ID of the officer
            time_period: Time period for calculation (day, week, month)
            
        Returns:
            Performance metrics
        """
        # Get the officer
        officer = self.security_manager.get_officer_by_id(officer_id)
        if not officer:
            return {"error": "Officer not found"}
        
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "day":
            start_time = end_time - timedelta(days=1)
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
        elif time_period == "month":
            start_time = end_time - timedelta(days=30)
        else:
            return {"error": "Invalid time period"}
        
        # Get events for the officer in the time range
        events = self.security_manager.get_events_by_officer(
            officer_id, start_time=start_time, end_time=end_time
        )
        
        # Calculate metrics
        total_passengers = sum(1 for event in events 
                             if event.event_type == SecurityEventType.PASSENGER_SCREENED 
                             and event.officer_id == officer_id)
        
        total_alarms = sum(1 for event in events 
                          if event.event_type == SecurityEventType.ALARM_TRIGGERED 
                          and event.officer_id == officer_id)
        
        total_secondary_screenings = sum(1 for event in events 
                                       if event.event_type == SecurityEventType.SECONDARY_SCREENING 
                                       and event.officer_id == officer_id)
        
        # Calculate hours worked
        shift_start_events = [e for e in events 
                            if e.event_type == SecurityEventType.OFFICER_SHIFT_START 
                            and e.officer_id == officer_id]
        
        shift_end_events = [e for e in events 
                          if e.event_type == SecurityEventType.OFFICER_SHIFT_END 
                          and e.officer_id == officer_id]
        
        total_hours = 0
        if shift_start_events:
            for start_event in shift_start_events:
                # Find the next end event after this start event
                next_end = None
                for end_event in shift_end_events:
                    if end_event.timestamp > start_event.timestamp:
                        if next_end is None or end_event.timestamp < next_end.timestamp:
                            next_end = end_event
                
                if next_end:
                    shift_hours = (next_end.timestamp - start_event.timestamp).total_seconds() / 3600
                else:
                    # Shift is still ongoing
                    shift_hours = (end_time - start_event.timestamp).total_seconds() / 3600
                
                total_hours += shift_hours
        
        # Calculate throughput (passengers per hour)
        throughput = total_passengers / total_hours if total_hours > 0 else 0
        
        # Calculate alarm rate
        alarm_rate = (total_alarms / total_passengers) if total_passengers > 0 else 0
        
        # Calculate secondary screening rate
        secondary_rate = (total_secondary_screenings / total_passengers) if total_passengers > 0 else 0
        
        return {
            "officer_id": officer_id,
            "officer_name": f"{officer.first_name} {officer.last_name}",
            "officer_badge": officer.badge_number,
            "time_period": time_period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "total_passengers": total_passengers,
            "total_hours": round(total_hours, 2),
            "throughput": round(throughput, 2),
            "alarm_rate": round(alarm_rate * 100, 2),  # Convert to percentage
            "secondary_screening_rate": round(secondary_rate * 100, 2)  # Convert to percentage
        }
    
    def calculate_system_performance(self, time_period: str = "day") -> Dict[str, Any]:
        """Calculate overall security system performance.
        
        Args:
            time_period: Time period for calculation (day, week, month)
            
        Returns:
            System performance metrics
        """
        # Check cache first
        cache_key = f"system_performance_{time_period}"
        if cache_key in self.analytics_cache and cache_key in self.cache_timestamps:
            timestamp = self.cache_timestamps[cache_key]
            age = (datetime.now() - timestamp).total_seconds()
            
            # Use cache if less than 15 minutes old
            if age <= 900:
                return self.analytics_cache[cache_key]
        
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "day":
            start_time = end_time - timedelta(days=1)
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
        elif time_period == "month":
            start_time = end_time - timedelta(days=30)
        else:
            return {"error": "Invalid time period"}
        
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Get all events in the time range
        events = self.security_manager.get_all_events(start_time=start_time, end_time=end_time)
        
        # Calculate metrics
        total_passengers = sum(1 for event in events 
                             if event.event_type == SecurityEventType.PASSENGER_SCREENED)
        
        total_alarms = sum(1 for event in events 
                          if event.event_type == SecurityEventType.ALARM_TRIGGERED)
        
        total_secondary_screenings = sum(1 for event in events 
                                       if event.event_type == SecurityEventType.SECONDARY_SCREENING)
        
        # Calculate processing times
        processing_times = []
        for checkpoint in checkpoints:
            checkpoint_events = [event for event in events if event.checkpoint_id == checkpoint.id]
            
            # Group events by passenger and lane
            passenger_lane_events = {}
            for event in checkpoint_events:
                if event.passenger_id and event.lane_id:
                    key = (event.passenger_id, event.lane_id)
                    if key not in passenger_lane_events:
                        passenger_lane_events[key] = []
                    passenger_lane_events[key].append(event)
            
            # Calculate processing time for each passenger through a lane
            for (passenger_id, lane_id), p_events in passenger_lane_events.items():
                entry_events = [e for e in p_events 
                              if e.event_type == SecurityEventType.PASSENGER_ENTERED_LANE]
                exit_events = [e for e in p_events 
                             if e.event_type == SecurityEventType.PASSENGER_EXITED_LANE]
                
                if entry_events and exit_events:
                    entry_time = min(e.timestamp for e in entry_events)
                    exit_time = max(e.timestamp for e in exit_events)
                    processing_time = (exit_time - entry_time).total_seconds()
                    processing_times.append(processing_time)
        
        avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
        
        # Calculate checkpoint utilization
        checkpoint_utilization = {}
        for checkpoint in checkpoints:
            # Get lanes for the checkpoint
            lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint.id)
            
            # Calculate lane utilization
            lane_utilization = {}
            for lane in lanes:
                lane_events = [event for event in events if event.lane_id == lane.id]
                
                # Calculate total time the lane was open
                open_events = [e for e in lane_events 
                             if e.event_type == SecurityEventType.LANE_OPENED]
                close_events = [e for e in lane_events 
                              if e.event_type == SecurityEventType.LANE_CLOSED]
                
                total_open_time = 0
                if open_events:
                    for open_event in open_events:
                        # Find the next close event after this open event
                        next_close = None
                        for close_event in close_events:
                            if close_event.timestamp > open_event.timestamp:
                                if next_close is None or close_event.timestamp < next_close.timestamp:
                                    next_close = close_event
                        
                        if next_close:
                            open_time = (next_close.timestamp - open_event.timestamp).total_seconds()
                        else:
                            # Lane is still open
                            open_time = (end_time - open_event.timestamp).total_seconds()
                        
                        total_open_time += open_time
                
                # Calculate utilization as percentage of time period
                total_period_seconds = (end_time - start_time).total_seconds()
                utilization = (total_open_time / total_period_seconds) if total_period_seconds > 0 else 0
                lane_utilization[lane.id] = utilization * 100  # Convert to percentage
            
            # Calculate average utilization across all lanes in the checkpoint
            avg_lane_utilization = sum(lane_utilization.values()) / len(lane_utilization) if lane_utilization else 0
            checkpoint_utilization[checkpoint.id] = avg_lane_utilization
        
        # Calculate average utilization across all checkpoints
        avg_checkpoint_utilization = sum(checkpoint_utilization.values()) / len(checkpoint_utilization) if checkpoint_utilization else 0
        
        # Calculate throughput (passengers per hour)
        period_hours = (end_time - start_time).total_seconds() / 3600
        throughput = total_passengers / period_hours if period_hours > 0 else 0
        
        # Calculate alarm rate
        alarm_rate = (total_alarms / total_passengers) if total_passengers > 0 else 0
        
        # Calculate secondary screening rate
        secondary_rate = (total_secondary_screenings / total_passengers) if total_passengers > 0 else 0
        
        # Calculate wait times if available
        wait_times = []
        for event in events:
            if hasattr(event, 'wait_time') and event.wait_time is not None:
                wait_times.append(event.wait_time)
        
        avg_wait_time = sum(wait_times) / len(wait_times) if wait_times else None
        
        # Calculate staffing level
        total_required_officers = 0
        total_actual_officers = 0
        
        for checkpoint in checkpoints:
            required = self.security_manager.get_required_staff_count(checkpoint.id)
            actual = len(self.security_manager.get_officers_by_checkpoint(checkpoint.id, status="on_duty"))
            
            total_required_officers += required
            total_actual_officers += actual
        
        staffing_level = (total_actual_officers / total_required_officers * 100) if total_required_officers > 0 else 0
        
        # Prepare result
        result = {
            "time_period": time_period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "total_passengers": total_passengers,
            "throughput": round(throughput, 2),
            "avg_processing_time": round(avg_processing_time, 2),
            "alarm_rate": round(alarm_rate * 100, 2),  # Convert to percentage
            "secondary_screening_rate": round(secondary_rate * 100, 2),  # Convert to percentage
            "avg_checkpoint_utilization": round(avg_checkpoint_utilization, 2),
            "checkpoint_utilization": {cp_id: round(util, 2) for cp_id, util in checkpoint_utilization.items()},
            "staffing_level": round(staffing_level, 2)
        }
        
        if avg_wait_time is not None:
            result["avg_wait_time"] = round(avg_wait_time, 2)
        
        # Cache the result
        self.analytics_cache[cache_key] = result
        self.cache_timestamps[cache_key] = datetime.now()
        
        return result
    
    def generate_checkpoint_report(self, checkpoint_id: str, 
                                 time_period: str = "day") -> Dict[str, Any]:
        """Generate a comprehensive report for a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            time_period: Time period for the report (day, week, month)
            
        Returns:
            Report data
        """
        # Get checkpoint efficiency metrics
        efficiency = self.calculate_checkpoint_efficiency(checkpoint_id, time_period)
        if "error" in efficiency:
            return efficiency
        
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "day":
            start_time = end_time - timedelta(days=1)
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
        elif time_period == "month":
            start_time = end_time - timedelta(days=30)
        else:
            return {"error": "Invalid time period"}
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        
        # Get officers for the checkpoint
        officers = self.security_manager.get_officers_by_checkpoint(checkpoint_id)
        
        # Get events for the checkpoint in the time range
        events = self.security_manager.get_events_by_checkpoint(
            checkpoint_id, start_time=start_time, end_time=end_time
        )
        
        # Calculate hourly throughput
        hourly_throughput = {}
        for hour in range(24):
            hour_events = [event for event in events 
                         if event.timestamp.hour == hour and 
                         event.event_type == SecurityEventType.PASSENGER_SCREENED]
            hourly_throughput[hour] = len(hour_events)
        
        # Calculate daily throughput if time period is week or month
        daily_throughput = {}
        if time_period in ["week", "month"]:
            current_date = start_time.date()
            while current_date <= end_time.date():
                day_events = [event for event in events 
                            if event.timestamp.date() == current_date and 
                            event.event_type == SecurityEventType.PASSENGER_SCREENED]
                daily_throughput[current_date.isoformat()] = len(day_events)
                current_date += timedelta(days=1)
        
        # Calculate lane performance
        lane_performance = {}
        for lane in lanes:
            lane_events = [event for event in events if event.lane_id == lane.id]
            
            # Calculate metrics for the lane
            total_passengers = sum(1 for event in lane_events 
                                 if event.event_type == SecurityEventType.PASSENGER_SCREENED)
            
            total_alarms = sum(1 for event in lane_events 
                              if event.event_type == SecurityEventType.ALARM_TRIGGERED)
            
            # Calculate processing times for the lane
            processing_times = []
            passenger_events = {}
            for event in lane_events:
                if event.passenger_id:
                    if event.passenger_id not in passenger_events:
                        passenger_events[event.passenger_id] = []
                    passenger_events[event.passenger_id].append(event)
            
            for passenger_id, p_events in passenger_events.items():
                entry_events = [e for e in p_events 
                              if e.event_type == SecurityEventType.PASSENGER_ENTERED_LANE]
                exit_events = [e for e in p_events 
                             if e.event_type == SecurityEventType.PASSENGER_EXITED_LANE]
                
                if entry_events and exit_events:
                    entry_time = min(e.timestamp for e in entry_events)
                    exit_time = max(e.timestamp for e in exit_events)
                    processing_time = (exit_time - entry_time).total_seconds()
                    processing_times.append(processing_time)
            
            avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0
            
            # Calculate alarm rate
            alarm_rate = (total_alarms / total_passengers) if total_passengers > 0 else 0
            
            lane_performance[lane.id] = {
                "lane_id": lane.id,
                "lane_type": lane.lane_type,
                "total_passengers": total_passengers,
                "avg_processing_time": round(avg_processing_time, 2),
                "alarm_rate": round(alarm_rate * 100, 2)  # Convert to percentage
            }
        
        # Calculate officer performance
        officer_performance = {}
        for officer in officers:
            officer_events = [event for event in events if event.officer_id == officer.id]
            
            # Calculate metrics for the officer
            total_passengers = sum(1 for event in officer_events 
                                 if event.event_type == SecurityEventType.PASSENGER_SCREENED)
            
            total_alarms = sum(1 for event in officer_events 
                              if event.event_type == SecurityEventType.ALARM_TRIGGERED)
            
            # Calculate alarm rate
            alarm_rate = (total_alarms / total_passengers) if total_passengers > 0 else 0
            
            officer_performance[officer.id] = {
                "officer_id": officer.id,
                "officer_name": f"{officer.first_name} {officer.last_name}",
                "officer_badge": officer.badge_number,
                "total_passengers": total_passengers,
                "alarm_rate": round(alarm_rate * 100, 2)  # Convert to percentage
            }
        
        # Prepare the report
        report = {
            "checkpoint_id": checkpoint_id,
            "checkpoint_name": checkpoint.name,
            "checkpoint_location": checkpoint.location,
            "checkpoint_terminal": checkpoint.terminal,
            "time_period": time_period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "efficiency": efficiency,
            "hourly_throughput": hourly_throughput,
            "lane_performance": lane_performance,
            "officer_performance": officer_performance,
            "total_lanes": len(lanes),
            "total_officers": len(officers),
            "report_generated": datetime.now().isoformat()
        }
        
        if time_period in ["week", "month"]:
            report["daily_throughput"] = daily_throughput
        
        # Save the report if data directory is set
        if self.data_directory:
            report_filename = f"checkpoint_{checkpoint_id}_{time_period}_{datetime.now().strftime('%Y%m%d')}.json"
            report_path = os.path.join(self.data_directory, report_filename)
            
            with open(report_path, "w") as f:
                json.dump(report, f, indent=2)
        
        return report
    
    def generate_system_report(self, time_period: str = "day") -> Dict[str, Any]:
        """Generate a comprehensive report for the entire security system.
        
        Args:
            time_period: Time period for the report (day, week, month)
            
        Returns:
            Report data
        """
        # Get system performance metrics
        performance = self.calculate_system_performance(time_period)
        if "error" in performance:
            return performance
        
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Get time range based on period
        end_time = datetime.now()
        if time_period == "day":
            start_time = end_time - timedelta(days=1)
        elif time_period == "week":
            start_time = end_time - timedelta(weeks=1)
        elif time_period == "month":
            start_time = end_time - timedelta(days=30)
        else:
            return {"error": "Invalid time period"}
        
        # Get all events in the time range
        events = self.security_manager.get_all_events(start_time=start_time, end_time=end_time)
        
        # Calculate hourly throughput across all checkpoints
        hourly_throughput = {}
        for hour in range(24):
            hour_events = [event for event in events 
                         if event.timestamp.hour == hour and 
                         event.event_type == SecurityEventType.PASSENGER_SCREENED]
            hourly_throughput[hour] = len(hour_events)
        
        # Calculate daily throughput if time period is week or month
        daily_throughput = {}
        if time_period in ["week", "month"]:
            current_date = start_time.date()
            while current_date <= end_time.date():
                day_events = [event for event in events 
                            if event.timestamp.date() == current_date and 
                            event.event_type == SecurityEventType.PASSENGER_SCREENED]
                daily_throughput[current_date.isoformat()] = len(day_events)
                current_date += timedelta(days=1)
        
        # Calculate checkpoint performance
        checkpoint_performance = {}
        for checkpoint in checkpoints:
            # Get checkpoint efficiency
            efficiency = self.calculate_checkpoint_efficiency(checkpoint.id, time_period)
            if "error" not in efficiency:
                checkpoint_performance[checkpoint.id] = {
                    "checkpoint_id": checkpoint.id,
                    "checkpoint_name": checkpoint.name,
                    "checkpoint_location": checkpoint.location,
                    "checkpoint_terminal": checkpoint.terminal,
                    "total_passengers": efficiency["total_passengers"],
                    "throughput": efficiency["throughput"],
                    "avg_processing_time": efficiency["avg_processing_time"],
                    "alarm_rate": efficiency["alarm_rate"],
                    "avg_lane_utilization": efficiency["avg_lane_utilization"]
                }
        
        # Calculate equipment performance
        equipment_performance = {}
        equipment_list = self.security_manager.get_all_equipment()
        
        for equipment in equipment_list:
            equipment_events = [event for event in events 
                              if hasattr(event, 'equipment_id') and event.equipment_id == equipment.id]
            
            # Calculate uptime
            downtime_events = [e for e in equipment_events 
                             if e.event_type == SecurityEventType.EQUIPMENT_FAILURE]
            
            total_downtime = 0
            for downtime_event in downtime_events:
                # Find the next repair event after this downtime event
                repair_events = [e for e in equipment_events 
                               if e.event_type == SecurityEventType.EQUIPMENT_REPAIRED and 
                               e.timestamp > downtime_event.timestamp]
                
                if repair_events:
                    repair_time = min(e.timestamp for e in repair_events)
                    downtime = (repair_time - downtime_event.timestamp).total_seconds()
                else:
                    # Equipment is still down
                    downtime = (end_time - downtime_event.timestamp).total_seconds()
                
                total_downtime += downtime
            
            # Calculate uptime percentage
            total_period_seconds = (end_time - start_time).total_seconds()
            uptime_percentage = ((total_period_seconds - total_downtime) / total_period_seconds * 100) \
                if total_period_seconds > 0 else 0
            
            equipment_performance[equipment.id] = {
                "equipment_id": equipment.id,
                "equipment_type": equipment.equipment_type,
                "equipment_model": equipment.model,
                "uptime_percentage": round(uptime_percentage, 2),
                "failure_count": len(downtime_events)
            }
        
        # Prepare the report
        report = {
            "time_period": time_period,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "performance": performance,
            "hourly_throughput": hourly_throughput,
            "checkpoint_performance": checkpoint_performance,
            "equipment_performance": equipment_performance,
            "total_checkpoints": len(checkpoints),
            "total_equipment": len(equipment_list),
            "report_generated": datetime.now().isoformat()
        }
        
        if time_period in ["week", "month"]:
            report["daily_throughput"] = daily_throughput
        
        # Save the report if data directory is set
        if self.data_directory:
            report_filename = f"security_system_{time_period}_{datetime.now().strftime('%Y%m%d')}.json"
            report_path = os.path.join(self.data_directory, report_filename)
            
            with open(report_path, "w") as f:
                json.dump(report, f, indent=2)
        
        return report
    
    def get_security_alerts(self, start_time: datetime = None, 
                          end_time: datetime = None, 
                          severity: str = None) -> List[Dict[str, Any]]:
        """Get security alerts from events.
        
        Args:
            start_time: Start time for alerts
            end_time: End time for alerts
            severity: Filter by severity (high, medium, low)
            
        Returns:
            List of alerts
        """
        if start_time is None:
            start_time = datetime.now() - timedelta(days=1)
        
        if end_time is None:
            end_time = datetime.now()
        
        # Get events that could be alerts
        alert_event_types = [
            SecurityEventType.ALARM_TRIGGERED,
            SecurityEventType.EQUIPMENT_FAILURE,
            SecurityEventType.SECURITY_INCIDENT,
            SecurityEventType.PROHIBITED_ITEM_FOUND
        ]
        
        events = self.security_manager.get_all_events(
            start_time=start_time, 
            end_time=end_time,
            event_types=alert_event_types
        )
        
        # Convert events to alerts
        alerts = []
        for event in events:
            # Determine severity based on event type and details
            event_severity = "medium"  # Default
            
            if event.event_type == SecurityEventType.SECURITY_INCIDENT:
                event_severity = "high"
            elif event.event_type == SecurityEventType.PROHIBITED_ITEM_FOUND:
                if hasattr(event, 'item_category') and event.item_category == "weapon":
                    event_severity = "high"
                else:
                    event_severity = "medium"
            elif event.event_type == SecurityEventType.EQUIPMENT_FAILURE:
                if hasattr(event, 'is_critical') and event.is_critical:
                    event_severity = "high"
                else:
                    event_severity = "low"
            elif event.event_type == SecurityEventType.ALARM_TRIGGERED:
                event_severity = "medium"
            
            # Filter by severity if specified
            if severity and event_severity != severity:
                continue
            
            # Create alert from event
            alert = {
                "id": str(uuid.uuid4()),
                "timestamp": event.timestamp.isoformat(),
                "event_type": event.event_type.name,
                "severity": event_severity,
                "description": self._get_event_description(event),
                "location": self._get_event_location(event),
                "event_id": event.id
            }
            
            alerts.append(alert)
        
        # Sort by timestamp (newest first)
        alerts.sort(key=lambda x: x["timestamp"], reverse=True)
        
        return alerts
    
    def _get_event_description(self, event: SecurityEvent) -> str:
        """Get a human-readable description of an event.
        
        Args:
            event: Security event
            
        Returns:
            Description of the event
        """
        if event.event_type == SecurityEventType.ALARM_TRIGGERED:
            lane = self.security_manager.get_lane_by_id(event.lane_id) if event.lane_id else None
            lane_info = f" at {lane.lane_type} lane" if lane else ""
            return f"Security alarm triggered{lane_info}"
        
        elif event.event_type == SecurityEventType.EQUIPMENT_FAILURE:
            equipment = self.security_manager.get_equipment_by_id(event.equipment_id) if event.equipment_id else None
            equipment_info = f" ({equipment.equipment_type} {equipment.model})" if equipment else ""
            return f"Equipment failure{equipment_info}"
        
        elif event.event_type == SecurityEventType.SECURITY_INCIDENT:
            return f"Security incident: {event.details if hasattr(event, 'details') else 'No details available'}"
        
        elif event.event_type == SecurityEventType.PROHIBITED_ITEM_FOUND:
            item_info = f"{event.item_category} - {event.item_description}" \
                if hasattr(event, 'item_category') and hasattr(event, 'item_description') \
                else "Prohibited item"
            return f"Prohibited item found: {item_info}"
        
        return f"Security event: {event.event_type.name}"
    
    def _get_event_location(self, event: SecurityEvent) -> str:
        """Get the location of an event.
        
        Args:
            event: Security event
            
        Returns:
            Location of the event
        """
        checkpoint = None
        lane = None
        
        if event.checkpoint_id:
            checkpoint = self.security_manager.get_checkpoint_by_id(event.checkpoint_id)
        
        if event.lane_id:
            lane = self.security_manager.get_lane_by_id(event.lane_id)
        
        if checkpoint and lane:
            return f"{checkpoint.terminal} - {checkpoint.name} - Lane {lane.lane_number}"
        elif checkpoint:
            return f"{checkpoint.terminal} - {checkpoint.name}"
        else:
            return "Unknown location"