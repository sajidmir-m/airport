from enum import Enum
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
import uuid


class CheckpointStatus(Enum):
    """Status of a security checkpoint."""
    OPERATIONAL = "operational"  # Fully operational
    REDUCED_CAPACITY = "reduced_capacity"  # Operating with reduced capacity
    HIGH_VOLUME = "high_volume"  # Operating but with high passenger volume
    MAINTENANCE = "maintenance"  # Under maintenance, partially operational
    CLOSED = "closed"  # Completely closed
    EMERGENCY = "emergency"  # Emergency situation


class Checkpoint:
    """Represents a security checkpoint in the airport."""
    
    def __init__(self, 
                 checkpoint_id: Optional[str] = None,
                 name: str = "",
                 location: str = "",
                 terminal: str = "",
                 status: CheckpointStatus = CheckpointStatus.OPERATIONAL,
                 max_lanes: int = 0):
        """Initialize a security checkpoint.
        
        Args:
            checkpoint_id: Unique identifier for the checkpoint (auto-generated if None)
            name: Name or identifier of the checkpoint
            location: Location description within the airport
            terminal: Terminal where the checkpoint is located
            status: Current operational status of the checkpoint
            max_lanes: Maximum number of security lanes this checkpoint can have
        """
        self.checkpoint_id = checkpoint_id or str(uuid.uuid4())
        self.name = name
        self.location = location
        self.terminal = terminal
        self.status = status
        self.max_lanes = max_lanes
        
        # Associated entities
        self.lanes: Set[str] = set()  # Lane IDs
        self.officers: Set[str] = set()  # Officer IDs
        self.equipment: Set[str] = set()  # Equipment IDs
        
        # Operational data
        self.current_queue_length: int = 0
        self.estimated_wait_time: int = 0  # in minutes
        self.passengers_processed_today: int = 0
        self.incidents_today: int = 0
        
        # Historical data
        self.daily_stats: Dict[str, Dict[str, Any]] = {}  # Date -> stats
        self.last_updated = datetime.now()
        self.notes: List[Dict[str, Any]] = []
    
    def update_status(self, new_status: CheckpointStatus, reason: str = "") -> None:
        """Update the operational status of the checkpoint.
        
        Args:
            new_status: The new status to set
            reason: Reason for the status change
        """
        old_status = self.status
        self.status = new_status
        self.last_updated = datetime.now()
        
        # Add a note about the status change
        self.add_note(f"Status changed from {old_status.value} to {new_status.value}: {reason}")
    
    def add_lane(self, lane_id: str) -> bool:
        """Add a security lane to this checkpoint.
        
        Args:
            lane_id: ID of the lane to add
            
        Returns:
            True if the lane was added, False if it couldn't be added
        """
        if len(self.lanes) >= self.max_lanes:
            return False
        
        self.lanes.add(lane_id)
        self.last_updated = datetime.now()
        return True
    
    def remove_lane(self, lane_id: str) -> bool:
        """Remove a security lane from this checkpoint.
        
        Args:
            lane_id: ID of the lane to remove
            
        Returns:
            True if the lane was removed, False if it wasn't found
        """
        if lane_id in self.lanes:
            self.lanes.remove(lane_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_officer(self, officer_id: str) -> None:
        """Assign a security officer to this checkpoint.
        
        Args:
            officer_id: ID of the officer to assign
        """
        self.officers.add(officer_id)
        self.last_updated = datetime.now()
    
    def remove_officer(self, officer_id: str) -> bool:
        """Remove a security officer from this checkpoint.
        
        Args:
            officer_id: ID of the officer to remove
            
        Returns:
            True if the officer was removed, False if not found
        """
        if officer_id in self.officers:
            self.officers.remove(officer_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_equipment(self, equipment_id: str) -> None:
        """Add security equipment to this checkpoint.
        
        Args:
            equipment_id: ID of the equipment to add
        """
        self.equipment.add(equipment_id)
        self.last_updated = datetime.now()
    
    def remove_equipment(self, equipment_id: str) -> bool:
        """Remove security equipment from this checkpoint.
        
        Args:
            equipment_id: ID of the equipment to remove
            
        Returns:
            True if the equipment was removed, False if not found
        """
        if equipment_id in self.equipment:
            self.equipment.remove(equipment_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def update_queue_info(self, queue_length: int, wait_time: int) -> None:
        """Update the current queue length and estimated wait time.
        
        Args:
            queue_length: Current number of passengers in queue
            wait_time: Estimated wait time in minutes
        """
        self.current_queue_length = queue_length
        self.estimated_wait_time = wait_time
        self.last_updated = datetime.now()
    
    def record_passenger_processed(self) -> None:
        """Record that a passenger has been processed through this checkpoint."""
        self.passengers_processed_today += 1
        self.last_updated = datetime.now()
    
    def record_incident(self) -> None:
        """Record that a security incident has occurred at this checkpoint."""
        self.incidents_today += 1
        self.last_updated = datetime.now()
    
    def reset_daily_counters(self) -> None:
        """Reset the daily counters and save the stats for the day."""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Save today's stats
        self.daily_stats[today] = {
            "passengers_processed": self.passengers_processed_today,
            "incidents": self.incidents_today,
            "max_queue_length": self.current_queue_length,  # This should ideally track max throughout the day
            "max_wait_time": self.estimated_wait_time,  # This should ideally track max throughout the day
        }
        
        # Reset counters
        self.passengers_processed_today = 0
        self.incidents_today = 0
        self.last_updated = datetime.now()
    
    def add_note(self, note: str) -> None:
        """Add a note about the checkpoint.
        
        Args:
            note: The note text to add
        """
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "note": note
        })
    
    def get_lane_count(self) -> Dict[str, int]:
        """Get the count of lanes by their status.
        
        Returns:
            Dictionary with counts of lanes by status
        """
        # This would typically query the lane objects to get their statuses
        # For now, we'll return a placeholder
        return {"total": len(self.lanes)}
    
    def get_officer_count(self) -> int:
        """Get the count of officers assigned to this checkpoint.
        
        Returns:
            Number of officers assigned
        """
        return len(self.officers)
    
    def get_equipment_count(self) -> int:
        """Get the count of equipment assigned to this checkpoint.
        
        Returns:
            Number of equipment items assigned
        """
        return len(self.equipment)
    
    def get_stats_for_date(self, date: str) -> Dict[str, Any]:
        """Get the statistics for a specific date.
        
        Args:
            date: Date string in format 'YYYY-MM-DD'
            
        Returns:
            Dictionary with statistics for the date, or empty dict if not found
        """
        return self.daily_stats.get(date, {})
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the checkpoint to a dictionary representation.
        
        Returns:
            Dictionary representation of the checkpoint
        """
        return {
            "checkpoint_id": self.checkpoint_id,
            "name": self.name,
            "location": self.location,
            "terminal": self.terminal,
            "status": self.status.value,
            "max_lanes": self.max_lanes,
            "lanes": list(self.lanes),
            "officers": list(self.officers),
            "equipment": list(self.equipment),
            "current_queue_length": self.current_queue_length,
            "estimated_wait_time": self.estimated_wait_time,
            "passengers_processed_today": self.passengers_processed_today,
            "incidents_today": self.incidents_today,
            "daily_stats": self.daily_stats,
            "last_updated": self.last_updated.isoformat(),
            "notes": self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Checkpoint':
        """Create a checkpoint from a dictionary representation.
        
        Args:
            data: Dictionary representation of a checkpoint
            
        Returns:
            Checkpoint object
        """
        checkpoint = cls(
            checkpoint_id=data.get("checkpoint_id"),
            name=data.get("name", ""),
            location=data.get("location", ""),
            terminal=data.get("terminal", ""),
            status=CheckpointStatus(data.get("status", CheckpointStatus.OPERATIONAL.value)),
            max_lanes=data.get("max_lanes", 0)
        )
        
        # Set associated entities
        checkpoint.lanes = set(data.get("lanes", []))
        checkpoint.officers = set(data.get("officers", []))
        checkpoint.equipment = set(data.get("equipment", []))
        
        # Set operational data
        checkpoint.current_queue_length = data.get("current_queue_length", 0)
        checkpoint.estimated_wait_time = data.get("estimated_wait_time", 0)
        checkpoint.passengers_processed_today = data.get("passengers_processed_today", 0)
        checkpoint.incidents_today = data.get("incidents_today", 0)
        
        # Set historical data
        checkpoint.daily_stats = data.get("daily_stats", {})
        
        if "last_updated" in data:
            try:
                checkpoint.last_updated = datetime.fromisoformat(data["last_updated"])
            except (ValueError, TypeError):
                checkpoint.last_updated = datetime.now()
        
        checkpoint.notes = data.get("notes", [])
        
        return checkpoint
    
    def __str__(self) -> str:
        """String representation of the checkpoint.
        
        Returns:
            String representation
        """
        return f"Checkpoint {self.name} ({self.checkpoint_id}): {self.status.value}"