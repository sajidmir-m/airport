from enum import Enum
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import uuid


class ShiftType(Enum):
    """Enum representing different shift types."""
    MORNING = "Morning"
    AFTERNOON = "Afternoon"
    EVENING = "Evening"
    NIGHT = "Night"
    OVERNIGHT = "Overnight"
    WEEKEND = "Weekend"
    HOLIDAY = "Holiday"
    ON_CALL = "On Call"
    CUSTOM = "Custom"


class Shift:
    """Class representing a work shift."""

    def __init__(self, shift_type: ShiftType, start_time: datetime, end_time: datetime,
                 location: str = None, department_id: str = None, notes: str = None):
        """
        Initialize a new shift.
        
        Args:
            shift_type: Type of shift (from ShiftType enum)
            start_time: Start time of the shift
            end_time: End time of the shift
            location: Location of the shift
            department_id: ID of the department the shift is for
            notes: Additional notes about the shift
        """
        self.shift_id = str(uuid.uuid4())
        self.shift_type = shift_type
        self.start_time = start_time
        self.end_time = end_time
        self.location = location
        self.department_id = department_id
        self.created_date = datetime.now()
        self.assigned_staff_ids = []
        self.required_staff_count = 0
        self.required_roles = []
        self.status = "Scheduled"
        self.breaks = []
        self.notes = []
        
        if notes:
            self.add_note(notes)

    def assign_staff(self, staff_id: str) -> None:
        """
        Assign a staff member to the shift.
        
        Args:
            staff_id: ID of the staff member
        """
        if staff_id not in self.assigned_staff_ids:
            self.assigned_staff_ids.append(staff_id)

    def remove_staff(self, staff_id: str) -> bool:
        """
        Remove a staff member from the shift.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            True if the staff member was removed, False otherwise
        """
        if staff_id in self.assigned_staff_ids:
            self.assigned_staff_ids.remove(staff_id)
            return True
        return False

    def set_required_staff(self, count: int, roles: List[str] = None) -> None:
        """
        Set the required staff count and roles for the shift.
        
        Args:
            count: Required number of staff members
            roles: List of required roles
        """
        self.required_staff_count = count
        if roles:
            self.required_roles = roles

    def update_status(self, status: str, reason: str = None) -> None:
        """
        Update the shift status.
        
        Args:
            status: New status (e.g., "Scheduled", "In Progress", "Completed", "Cancelled")
            reason: Reason for the status change
        """
        old_status = self.status
        self.status = status
        
        # Add a note about the status change
        if reason:
            self.add_note(f"Status changed from {old_status} to {status}: {reason}")
        else:
            self.add_note(f"Status changed from {old_status} to {status}")

    def add_break(self, break_type: str, duration_minutes: int, 
                 start_time: datetime = None) -> Dict:
        """
        Add a break to the shift.
        
        Args:
            break_type: Type of break (e.g., "Lunch", "Rest")
            duration_minutes: Duration of the break in minutes
            start_time: Start time of the break (defaults to None, to be set when break starts)
            
        Returns:
            The break entry that was added
        """
        break_entry = {
            "break_id": str(uuid.uuid4()),
            "break_type": break_type,
            "duration_minutes": duration_minutes,
            "start_time": start_time,
            "end_time": start_time + timedelta(minutes=duration_minutes) if start_time else None,
            "added_date": datetime.now()
        }
        self.breaks.append(break_entry)
        return break_entry

    def update_break(self, break_id: str, start_time: datetime = None, 
                    end_time: datetime = None, actual_duration_minutes: int = None) -> bool:
        """
        Update a break in the shift.
        
        Args:
            break_id: ID of the break to update
            start_time: New start time of the break
            end_time: New end time of the break
            actual_duration_minutes: Actual duration of the break in minutes
            
        Returns:
            True if the break was updated, False otherwise
        """
        for break_entry in self.breaks:
            if break_entry["break_id"] == break_id:
                if start_time:
                    break_entry["start_time"] = start_time
                if end_time:
                    break_entry["end_time"] = end_time
                if actual_duration_minutes:
                    break_entry["actual_duration_minutes"] = actual_duration_minutes
                break_entry["updated_date"] = datetime.now()
                return True
        return False

    def add_note(self, note: str, author: str = "System") -> None:
        """
        Add a note about the shift.
        
        Args:
            note: Note text
            author: Author of the note
        """
        note_entry = {
            "note": note,
            "author": author,
            "timestamp": datetime.now()
        }
        self.notes.append(note_entry)

    def get_duration_hours(self) -> float:
        """
        Calculate the duration of the shift in hours.
        
        Returns:
            Duration in hours
        """
        if not self.start_time or not self.end_time:
            return 0.0
        
        delta = self.end_time - self.start_time
        return delta.total_seconds() / 3600

    def is_staffed(self) -> bool:
        """
        Check if the shift is fully staffed.
        
        Returns:
            True if the shift is fully staffed, False otherwise
        """
        return len(self.assigned_staff_ids) >= self.required_staff_count

    def get_staffing_percentage(self) -> float:
        """
        Calculate the staffing percentage.
        
        Returns:
            Staffing percentage (0-100)
        """
        if self.required_staff_count == 0:
            return 100.0
        
        return (len(self.assigned_staff_ids) / self.required_staff_count) * 100

    def is_active(self, at_time: datetime = None) -> bool:
        """
        Check if the shift is active at the specified time.
        
        Args:
            at_time: Time to check (defaults to current time)
            
        Returns:
            True if the shift is active, False otherwise
        """
        if not at_time:
            at_time = datetime.now()
        
        return self.start_time <= at_time <= self.end_time

    def to_dict(self) -> Dict:
        """
        Convert the shift object to a dictionary.
        
        Returns:
            Dictionary representation of the shift
        """
        return {
            "shift_id": self.shift_id,
            "shift_type": self.shift_type.value if self.shift_type else None,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "location": self.location,
            "department_id": self.department_id,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "assigned_staff_ids": self.assigned_staff_ids,
            "required_staff_count": self.required_staff_count,
            "required_roles": self.required_roles,
            "status": self.status,
            "breaks": [{
                **break_entry,
                "start_time": break_entry["start_time"].isoformat() if break_entry.get("start_time") else None,
                "end_time": break_entry["end_time"].isoformat() if break_entry.get("end_time") else None,
                "added_date": break_entry["added_date"].isoformat() if break_entry.get("added_date") else None,
                "updated_date": break_entry.get("updated_date").isoformat() if break_entry.get("updated_date") else None
            } for break_entry in self.breaks],
            "notes": [{
                **note,
                "timestamp": note["timestamp"].isoformat() if note.get("timestamp") else None
            } for note in self.notes]
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Shift':
        """
        Create a shift object from a dictionary.
        
        Args:
            data: Dictionary representation of a shift
            
        Returns:
            Shift object
        """
        shift = cls(
            shift_type=ShiftType(data["shift_type"]) if data.get("shift_type") else None,
            start_time=datetime.fromisoformat(data["start_time"]) if data.get("start_time") else None,
            end_time=datetime.fromisoformat(data["end_time"]) if data.get("end_time") else None,
            location=data.get("location"),
            department_id=data.get("department_id")
        )
        
        shift.shift_id = data["shift_id"]
        shift.created_date = datetime.fromisoformat(data["created_date"]) if data.get("created_date") else None
        shift.assigned_staff_ids = data.get("assigned_staff_ids", [])
        shift.required_staff_count = data.get("required_staff_count", 0)
        shift.required_roles = data.get("required_roles", [])
        shift.status = data.get("status", "Scheduled")
        shift.breaks = data.get("breaks", [])
        shift.notes = data.get("notes", [])
        
        return shift