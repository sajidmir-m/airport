from enum import Enum
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
import uuid


class LaneStatus(Enum):
    """Status of a security lane."""
    OPEN = "open"  # Lane is open and operational
    CLOSED = "closed"  # Lane is closed
    MAINTENANCE = "maintenance"  # Lane is under maintenance
    STAFFING = "staffing"  # Lane is being staffed, not yet operational
    INCIDENT = "incident"  # Lane has an ongoing incident


class LaneType(Enum):
    """Type of security lane."""
    STANDARD = "standard"  # Standard screening lane
    PREMIUM = "premium"  # Premium/expedited screening lane
    EMPLOYEE = "employee"  # Employee screening lane
    SPECIAL_NEEDS = "special_needs"  # Lane for passengers with special needs
    CREW = "crew"  # Lane for flight crew


class SecurityLane:
    """Represents a security screening lane within a checkpoint."""
    
    def __init__(self, 
                 lane_id: Optional[str] = None,
                 lane_number: str = "",
                 checkpoint_id: str = "",
                 lane_type: LaneType = LaneType.STANDARD,
                 status: LaneStatus = LaneStatus.CLOSED):
        """Initialize a security lane.
        
        Args:
            lane_id: Unique identifier for the lane (auto-generated if None)
            lane_number: Lane number or identifier within the checkpoint
            checkpoint_id: ID of the checkpoint this lane belongs to
            lane_type: Type of security lane
            status: Current operational status of the lane
        """
        self.lane_id = lane_id or str(uuid.uuid4())
        self.lane_number = lane_number
        self.checkpoint_id = checkpoint_id
        self.lane_type = lane_type
        self.status = status
        
        # Associated entities
        self.assigned_officers: Set[str] = set()  # Officer IDs
        self.equipment: Set[str] = set()  # Equipment IDs
        
        # Operational data
        self.current_queue_length: int = 0
        self.passengers_processed_today: int = 0
        self.incidents_today: int = 0
        self.average_processing_time: float = 0.0  # in seconds
        self.total_processing_time: float = 0.0  # in seconds
        self.processing_count: int = 0
        
        # Historical data
        self.daily_stats: Dict[str, Dict[str, Any]] = {}  # Date -> stats
        self.last_opened: Optional[datetime] = None
        self.last_closed: Optional[datetime] = None
        self.last_updated = datetime.now()
        self.notes: List[Dict[str, Any]] = []
    
    def update_status(self, new_status: LaneStatus, reason: str = "") -> None:
        """Update the operational status of the lane.
        
        Args:
            new_status: The new status to set
            reason: Reason for the status change
        """
        old_status = self.status
        self.status = new_status
        self.last_updated = datetime.now()
        
        # Track opening and closing times
        if new_status == LaneStatus.OPEN and old_status != LaneStatus.OPEN:
            self.last_opened = datetime.now()
        elif old_status == LaneStatus.OPEN and new_status != LaneStatus.OPEN:
            self.last_closed = datetime.now()
        
        # Add a note about the status change
        self.add_note(f"Status changed from {old_status.value} to {new_status.value}: {reason}")
    
    def open_lane(self, reason: str = "") -> bool:
        """Open the security lane.
        
        Args:
            reason: Reason for opening the lane
            
        Returns:
            True if the lane was opened, False if it couldn't be opened
        """
        # Check if we have the minimum required officers and equipment
        if len(self.assigned_officers) < 2:  # Assuming minimum 2 officers required
            self.add_note(f"Cannot open lane: Insufficient officers ({len(self.assigned_officers)}/2)")
            return False
        
        if len(self.equipment) < 1:  # Assuming minimum 1 equipment required
            self.add_note(f"Cannot open lane: Insufficient equipment ({len(self.equipment)}/1)")
            return False
        
        self.update_status(LaneStatus.OPEN, reason)
        return True
    
    def close_lane(self, reason: str = "") -> None:
        """Close the security lane.
        
        Args:
            reason: Reason for closing the lane
        """
        self.update_status(LaneStatus.CLOSED, reason)
    
    def set_maintenance(self, reason: str = "") -> None:
        """Set the lane to maintenance status.
        
        Args:
            reason: Reason for maintenance
        """
        self.update_status(LaneStatus.MAINTENANCE, reason)
    
    def report_incident(self, incident_details: str) -> None:
        """Report a security incident in this lane.
        
        Args:
            incident_details: Details of the incident
        """
        self.update_status(LaneStatus.INCIDENT, incident_details)
        self.incidents_today += 1
        self.add_note(f"Incident reported: {incident_details}")
    
    def resolve_incident(self, resolution_details: str) -> None:
        """Resolve a security incident in this lane.
        
        Args:
            resolution_details: Details of how the incident was resolved
        """
        if self.status == LaneStatus.INCIDENT:
            self.update_status(LaneStatus.OPEN, f"Incident resolved: {resolution_details}")
    
    def assign_officer(self, officer_id: str) -> None:
        """Assign a security officer to this lane.
        
        Args:
            officer_id: ID of the officer to assign
        """
        self.assigned_officers.add(officer_id)
        self.last_updated = datetime.now()
        self.add_note(f"Officer {officer_id} assigned to lane")
    
    def remove_officer(self, officer_id: str) -> bool:
        """Remove a security officer from this lane.
        
        Args:
            officer_id: ID of the officer to remove
            
        Returns:
            True if the officer was removed, False if not found
        """
        if officer_id in self.assigned_officers:
            self.assigned_officers.remove(officer_id)
            self.last_updated = datetime.now()
            self.add_note(f"Officer {officer_id} removed from lane")
            
            # If removing an officer leaves us below minimum staffing, close the lane
            if self.status == LaneStatus.OPEN and len(self.assigned_officers) < 2:
                self.close_lane("Insufficient staffing")
            
            return True
        return False
    
    def add_equipment(self, equipment_id: str) -> None:
        """Add security equipment to this lane.
        
        Args:
            equipment_id: ID of the equipment to add
        """
        self.equipment.add(equipment_id)
        self.last_updated = datetime.now()
        self.add_note(f"Equipment {equipment_id} added to lane")
    
    def remove_equipment(self, equipment_id: str) -> bool:
        """Remove security equipment from this lane.
        
        Args:
            equipment_id: ID of the equipment to remove
            
        Returns:
            True if the equipment was removed, False if not found
        """
        if equipment_id in self.equipment:
            self.equipment.remove(equipment_id)
            self.last_updated = datetime.now()
            self.add_note(f"Equipment {equipment_id} removed from lane")
            
            # If removing equipment leaves us below minimum requirements, close the lane
            if self.status == LaneStatus.OPEN and len(self.equipment) < 1:
                self.close_lane("Insufficient equipment")
            
            return True
        return False
    
    def update_queue_length(self, queue_length: int) -> None:
        """Update the current queue length for this lane.
        
        Args:
            queue_length: Current number of passengers in queue
        """
        self.current_queue_length = queue_length
        self.last_updated = datetime.now()
    
    def record_passenger_processed(self, processing_time: float) -> None:
        """Record that a passenger has been processed through this lane.
        
        Args:
            processing_time: Time taken to process the passenger in seconds
        """
        self.passengers_processed_today += 1
        self.total_processing_time += processing_time
        self.processing_count += 1
        
        # Update average processing time
        if self.processing_count > 0:
            self.average_processing_time = self.total_processing_time / self.processing_count
        
        self.last_updated = datetime.now()
    
    def reset_daily_counters(self) -> None:
        """Reset the daily counters and save the stats for the day."""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Save today's stats
        self.daily_stats[today] = {
            "passengers_processed": self.passengers_processed_today,
            "incidents": self.incidents_today,
            "average_processing_time": self.average_processing_time,
            "total_processing_time": self.total_processing_time,
            "processing_count": self.processing_count
        }
        
        # Reset counters
        self.passengers_processed_today = 0
        self.incidents_today = 0
        self.total_processing_time = 0.0
        self.processing_count = 0
        self.average_processing_time = 0.0
        self.last_updated = datetime.now()
    
    def add_note(self, note: str) -> None:
        """Add a note about the lane.
        
        Args:
            note: The note text to add
        """
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "note": note
        })
    
    def get_operational_time(self) -> Optional[float]:
        """Get the operational time of the lane today in hours.
        
        Returns:
            Operational time in hours, or None if not opened today
        """
        if not self.last_opened:
            return None
        
        end_time = self.last_closed if self.last_closed else datetime.now()
        
        # Check if last_opened is from today
        if self.last_opened.date() == datetime.now().date():
            delta = end_time - self.last_opened
            return delta.total_seconds() / 3600  # Convert to hours
        
        return None
    
    def get_stats_for_date(self, date: str) -> Dict[str, Any]:
        """Get the statistics for a specific date.
        
        Args:
            date: Date string in format 'YYYY-MM-DD'
            
        Returns:
            Dictionary with statistics for the date, or empty dict if not found
        """
        return self.daily_stats.get(date, {})
    
    def get_throughput_rate(self) -> Optional[float]:
        """Calculate the current passenger throughput rate per hour.
        
        Returns:
            Passengers processed per hour, or None if no operational time
        """
        operational_time = self.get_operational_time()
        if operational_time and operational_time > 0:
            return self.passengers_processed_today / operational_time
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the security lane to a dictionary representation.
        
        Returns:
            Dictionary representation of the security lane
        """
        return {
            "lane_id": self.lane_id,
            "lane_number": self.lane_number,
            "checkpoint_id": self.checkpoint_id,
            "lane_type": self.lane_type.value,
            "status": self.status.value,
            "assigned_officers": list(self.assigned_officers),
            "equipment": list(self.equipment),
            "current_queue_length": self.current_queue_length,
            "passengers_processed_today": self.passengers_processed_today,
            "incidents_today": self.incidents_today,
            "average_processing_time": self.average_processing_time,
            "total_processing_time": self.total_processing_time,
            "processing_count": self.processing_count,
            "daily_stats": self.daily_stats,
            "last_opened": self.last_opened.isoformat() if self.last_opened else None,
            "last_closed": self.last_closed.isoformat() if self.last_closed else None,
            "last_updated": self.last_updated.isoformat(),
            "notes": self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SecurityLane':
        """Create a security lane from a dictionary representation.
        
        Args:
            data: Dictionary representation of a security lane
            
        Returns:
            SecurityLane object
        """
        lane = cls(
            lane_id=data.get("lane_id"),
            lane_number=data.get("lane_number", ""),
            checkpoint_id=data.get("checkpoint_id", ""),
            lane_type=LaneType(data.get("lane_type", LaneType.STANDARD.value)),
            status=LaneStatus(data.get("status", LaneStatus.CLOSED.value))
        )
        
        # Set associated entities
        lane.assigned_officers = set(data.get("assigned_officers", []))
        lane.equipment = set(data.get("equipment", []))
        
        # Set operational data
        lane.current_queue_length = data.get("current_queue_length", 0)
        lane.passengers_processed_today = data.get("passengers_processed_today", 0)
        lane.incidents_today = data.get("incidents_today", 0)
        lane.average_processing_time = data.get("average_processing_time", 0.0)
        lane.total_processing_time = data.get("total_processing_time", 0.0)
        lane.processing_count = data.get("processing_count", 0)
        
        # Set historical data
        lane.daily_stats = data.get("daily_stats", {})
        
        if "last_opened" in data and data["last_opened"]:
            try:
                lane.last_opened = datetime.fromisoformat(data["last_opened"])
            except (ValueError, TypeError):
                lane.last_opened = None
        
        if "last_closed" in data and data["last_closed"]:
            try:
                lane.last_closed = datetime.fromisoformat(data["last_closed"])
            except (ValueError, TypeError):
                lane.last_closed = None
        
        if "last_updated" in data:
            try:
                lane.last_updated = datetime.fromisoformat(data["last_updated"])
            except (ValueError, TypeError):
                lane.last_updated = datetime.now()
        
        lane.notes = data.get("notes", [])
        
        return lane
    
    def __str__(self) -> str:
        """String representation of the security lane.
        
        Returns:
            String representation
        """
        return f"Lane {self.lane_number} ({self.lane_id}): {self.status.value}, Type: {self.lane_type.value}"