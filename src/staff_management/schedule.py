from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Any, Union
import uuid
from .shift import ShiftType


class ScheduleEntry:
    """Class representing a schedule entry for staff shifts."""

    def __init__(self, staff_id: str, shift_type: ShiftType, start_time: datetime, end_time: datetime,
                 location: str = None, department_id: str = None, recurring: bool = False,
                 recurrence_pattern: Dict = None, notes: str = None):
        """
        Initialize a new schedule entry.
        
        Args:
            staff_id: ID of the staff member
            shift_type: Type of shift (from ShiftType enum)
            start_time: Start time of the shift
            end_time: End time of the shift
            location: Location of the shift
            department_id: ID of the department the shift is for
            recurring: Whether the shift is recurring
            recurrence_pattern: Pattern of recurrence (e.g., daily, weekly, monthly)
            notes: Additional notes about the schedule entry
        """
        self.entry_id = str(uuid.uuid4())
        self.staff_id = staff_id
        self.shift_type = shift_type
        self.start_time = start_time
        self.end_time = end_time
        self.location = location
        self.department_id = department_id
        self.created_date = datetime.now()
        self.recurring = recurring
        self.recurrence_pattern = recurrence_pattern or {}
        self.status = "Active"
        self.notes = []
        self.shift_ids = []  # IDs of shifts generated from this schedule entry
        
        if notes:
            self.add_note(notes)

    def set_recurrence(self, recurring: bool, pattern: Dict = None) -> None:
        """
        Set the recurrence pattern for the schedule entry.
        
        Args:
            recurring: Whether the shift is recurring
            pattern: Pattern of recurrence (e.g., daily, weekly, monthly)
        """
        self.recurring = recurring
        if pattern:
            self.recurrence_pattern = pattern

    def set_daily_recurrence(self, interval: int = 1, end_date: date = None, 
                            max_occurrences: int = None) -> None:
        """
        Set a daily recurrence pattern.
        
        Args:
            interval: Number of days between occurrences
            end_date: End date of the recurrence
            max_occurrences: Maximum number of occurrences
        """
        self.recurring = True
        self.recurrence_pattern = {
            "type": "daily",
            "interval": interval,
            "end_date": end_date,
            "max_occurrences": max_occurrences
        }

    def set_weekly_recurrence(self, days_of_week: List[int], interval: int = 1, 
                             end_date: date = None, max_occurrences: int = None) -> None:
        """
        Set a weekly recurrence pattern.
        
        Args:
            days_of_week: Days of the week (0=Monday, 6=Sunday)
            interval: Number of weeks between occurrences
            end_date: End date of the recurrence
            max_occurrences: Maximum number of occurrences
        """
        self.recurring = True
        self.recurrence_pattern = {
            "type": "weekly",
            "days_of_week": days_of_week,
            "interval": interval,
            "end_date": end_date,
            "max_occurrences": max_occurrences
        }

    def set_monthly_recurrence(self, day_of_month: int = None, day_position: Dict = None, 
                              interval: int = 1, end_date: date = None, 
                              max_occurrences: int = None) -> None:
        """
        Set a monthly recurrence pattern.
        
        Args:
            day_of_month: Day of the month (1-31)
            day_position: Position of a day (e.g., {"position": "first", "day": "monday"})
            interval: Number of months between occurrences
            end_date: End date of the recurrence
            max_occurrences: Maximum number of occurrences
        """
        self.recurring = True
        self.recurrence_pattern = {
            "type": "monthly",
            "day_of_month": day_of_month,
            "day_position": day_position,
            "interval": interval,
            "end_date": end_date,
            "max_occurrences": max_occurrences
        }

    def update_status(self, status: str, reason: str = None) -> None:
        """
        Update the status of the schedule entry.
        
        Args:
            status: New status (e.g., "Active", "Inactive", "Cancelled")
            reason: Reason for the status change
        """
        old_status = self.status
        self.status = status
        
        # Add a note about the status change
        if reason:
            self.add_note(f"Status changed from {old_status} to {status}: {reason}")
        else:
            self.add_note(f"Status changed from {old_status} to {status}")

    def add_note(self, note: str, author: str = "System") -> None:
        """
        Add a note about the schedule entry.
        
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

    def add_shift_id(self, shift_id: str) -> None:
        """
        Add a shift ID to the list of shifts generated from this schedule entry.
        
        Args:
            shift_id: ID of the shift
        """
        if shift_id not in self.shift_ids:
            self.shift_ids.append(shift_id)

    def get_next_occurrence(self, after_date: date = None) -> Optional[datetime]:
        """
        Get the next occurrence of the shift based on the recurrence pattern.
        
        Args:
            after_date: Date to start looking from (defaults to today)
            
        Returns:
            Next occurrence date and time, or None if no more occurrences
        """
        if not self.recurring or not self.recurrence_pattern:
            return None
        
        if not after_date:
            after_date = date.today()
        
        # Convert after_date to datetime for comparison
        after_datetime = datetime.combine(after_date, datetime.min.time())
        
        # Check if we've reached the end date or max occurrences
        end_date = self.recurrence_pattern.get("end_date")
        if end_date and after_date > end_date:
            return None
        
        max_occurrences = self.recurrence_pattern.get("max_occurrences")
        if max_occurrences and len(self.shift_ids) >= max_occurrences:
            return None
        
        recurrence_type = self.recurrence_pattern.get("type")
        interval = self.recurrence_pattern.get("interval", 1)
        
        if recurrence_type == "daily":
            # For daily recurrence, find the next day that's after after_date
            start_date = self.start_time.date()
            days_since_start = (after_date - start_date).days
            days_to_add = interval - (days_since_start % interval)
            if days_to_add == interval:
                days_to_add = 0
            
            next_date = after_date + timedelta(days=days_to_add)
            next_time = datetime.combine(next_date, self.start_time.time())
            
            if next_time <= after_datetime:
                next_date = next_date + timedelta(days=interval)
                next_time = datetime.combine(next_date, self.start_time.time())
            
            return next_time
        
        elif recurrence_type == "weekly":
            # For weekly recurrence, find the next day of the week that's in the pattern
            days_of_week = self.recurrence_pattern.get("days_of_week", [])
            if not days_of_week:
                return None
            
            # Convert to Python's day of week (0=Monday, 6=Sunday)
            current_day_of_week = after_date.weekday()
            
            # Find the next day of the week in the pattern
            days_to_add = None
            for day in sorted(days_of_week):
                if day > current_day_of_week:
                    days_to_add = day - current_day_of_week
                    break
            
            # If no day found, go to the next week
            if days_to_add is None:
                days_to_add = 7 - current_day_of_week + min(days_of_week)
            
            next_date = after_date + timedelta(days=days_to_add)
            next_time = datetime.combine(next_date, self.start_time.time())
            
            if next_time <= after_datetime:
                # Go to the next week
                days_to_add = 7 - current_day_of_week + min(days_of_week)
                next_date = after_date + timedelta(days=days_to_add)
                next_time = datetime.combine(next_date, self.start_time.time())
            
            return next_time
        
        elif recurrence_type == "monthly":
            # For monthly recurrence, find the next month that matches the pattern
            day_of_month = self.recurrence_pattern.get("day_of_month")
            day_position = self.recurrence_pattern.get("day_position")
            
            if day_of_month:
                # Simple case: same day each month
                next_date = after_date.replace(day=1)  # Start from the first day of the month
                
                # If we're already past this month's occurrence, go to next month
                if after_date.day >= day_of_month:
                    next_date = (next_date.replace(day=28) + timedelta(days=4)).replace(day=1)  # Go to next month
                
                # Set the day of month, handling cases where the day might not exist in the month
                last_day = (next_date.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
                next_date = next_date.replace(day=min(day_of_month, last_day.day))
                
                next_time = datetime.combine(next_date, self.start_time.time())
                return next_time
            
            elif day_position:
                # Complex case: e.g., "first Monday of the month"
                position = day_position.get("position")  # e.g., "first", "second", "last"
                day = day_position.get("day")  # e.g., "monday", "tuesday"
                
                # This is a simplified implementation and would need more complex logic
                # for a complete solution
                return None
        
        return None

    def get_occurrences(self, start_date: date, end_date: date) -> List[datetime]:
        """
        Get all occurrences of the shift between the start and end dates.
        
        Args:
            start_date: Start date to look from
            end_date: End date to look until
            
        Returns:
            List of occurrence dates and times
        """
        occurrences = []
        
        if not self.recurring:
            # For non-recurring entries, just check if the start_time is within the range
            if start_date <= self.start_time.date() <= end_date:
                occurrences.append(self.start_time)
            return occurrences
        
        # For recurring entries, find all occurrences within the range
        current_date = start_date
        while current_date <= end_date:
            next_occurrence = self.get_next_occurrence(current_date)
            if not next_occurrence or next_occurrence.date() > end_date:
                break
            
            occurrences.append(next_occurrence)
            current_date = next_occurrence.date() + timedelta(days=1)
        
        return occurrences

    def to_dict(self) -> Dict:
        """
        Convert the schedule entry object to a dictionary.
        
        Returns:
            Dictionary representation of the schedule entry
        """
        return {
            "entry_id": self.entry_id,
            "staff_id": self.staff_id,
            "shift_type": self.shift_type.value if self.shift_type else None,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "location": self.location,
            "department_id": self.department_id,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "recurring": self.recurring,
            "recurrence_pattern": {
                **self.recurrence_pattern,
                "end_date": self.recurrence_pattern.get("end_date").isoformat() if self.recurrence_pattern.get("end_date") else None
            } if self.recurrence_pattern else {},
            "status": self.status,
            "notes": [{
                **note,
                "timestamp": note["timestamp"].isoformat() if note.get("timestamp") else None
            } for note in self.notes],
            "shift_ids": self.shift_ids
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'ScheduleEntry':
        """
        Create a schedule entry object from a dictionary.
        
        Args:
            data: Dictionary representation of a schedule entry
            
        Returns:
            ScheduleEntry object
        """
        entry = cls(
            staff_id=data["staff_id"],
            shift_type=ShiftType(data["shift_type"]) if data.get("shift_type") else None,
            start_time=datetime.fromisoformat(data["start_time"]) if data.get("start_time") else None,
            end_time=datetime.fromisoformat(data["end_time"]) if data.get("end_time") else None,
            location=data.get("location"),
            department_id=data.get("department_id"),
            recurring=data.get("recurring", False)
        )
        
        entry.entry_id = data["entry_id"]
        entry.created_date = datetime.fromisoformat(data["created_date"]) if data.get("created_date") else None
        
        # Handle recurrence pattern with date conversion
        recurrence_pattern = data.get("recurrence_pattern", {})
        if recurrence_pattern and recurrence_pattern.get("end_date"):
            recurrence_pattern["end_date"] = date.fromisoformat(recurrence_pattern["end_date"])
        entry.recurrence_pattern = recurrence_pattern
        
        entry.status = data.get("status", "Active")
        entry.notes = data.get("notes", [])
        entry.shift_ids = data.get("shift_ids", [])
        
        return entry


class Schedule:
    """Class representing a staff schedule."""

    def __init__(self):
        """
        Initialize a new schedule.
        """
        self.entries = {}  # Dictionary of schedule entries by entry_id
        self.created_date = datetime.now()

    def add_entry(self, entry: ScheduleEntry) -> str:
        """
        Add a schedule entry.
        
        Args:
            entry: ScheduleEntry object
            
        Returns:
            ID of the added entry
        """
        self.entries[entry.entry_id] = entry
        return entry.entry_id

    def remove_entry(self, entry_id: str) -> bool:
        """
        Remove a schedule entry.
        
        Args:
            entry_id: ID of the entry to remove
            
        Returns:
            True if the entry was removed, False otherwise
        """
        if entry_id in self.entries:
            del self.entries[entry_id]
            return True
        return False

    def get_entry(self, entry_id: str) -> Optional[ScheduleEntry]:
        """
        Get a schedule entry by ID.
        
        Args:
            entry_id: ID of the entry to get
            
        Returns:
            ScheduleEntry object or None if not found
        """
        return self.entries.get(entry_id)

    def get_entries_by_staff(self, staff_id: str) -> List[ScheduleEntry]:
        """
        Get all schedule entries for a staff member.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            List of ScheduleEntry objects
        """
        return [entry for entry in self.entries.values() if entry.staff_id == staff_id]

    def get_entries_by_department(self, department_id: str) -> List[ScheduleEntry]:
        """
        Get all schedule entries for a department.
        
        Args:
            department_id: ID of the department
            
        Returns:
            List of ScheduleEntry objects
        """
        return [entry for entry in self.entries.values() if entry.department_id == department_id]

    def get_entries_by_date_range(self, start_date: date, end_date: date) -> List[Dict]:
        """
        Get all schedule entries that occur within a date range.
        
        Args:
            start_date: Start date of the range
            end_date: End date of the range
            
        Returns:
            List of dictionaries with entry and occurrence time
        """
        results = []
        
        for entry in self.entries.values():
            if entry.status != "Active":
                continue
            
            if not entry.recurring:
                # For non-recurring entries, check if the start_time is within the range
                if start_date <= entry.start_time.date() <= end_date:
                    results.append({
                        "entry": entry,
                        "occurrence": entry.start_time
                    })
            else:
                # For recurring entries, find all occurrences within the range
                occurrences = entry.get_occurrences(start_date, end_date)
                for occurrence in occurrences:
                    results.append({
                        "entry": entry,
                        "occurrence": occurrence
                    })
        
        # Sort by occurrence time
        results.sort(key=lambda x: x["occurrence"])
        
        return results

    def get_entries_by_date(self, date_value: date) -> List[Dict]:
        """
        Get all schedule entries that occur on a specific date.
        
        Args:
            date_value: Date to check
            
        Returns:
            List of dictionaries with entry and occurrence time
        """
        return self.get_entries_by_date_range(date_value, date_value)

    def to_dict(self) -> Dict:
        """
        Convert the schedule object to a dictionary.
        
        Returns:
            Dictionary representation of the schedule
        """
        return {
            "entries": {entry_id: entry.to_dict() for entry_id, entry in self.entries.items()},
            "created_date": self.created_date.isoformat() if self.created_date else None
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Schedule':
        """
        Create a schedule object from a dictionary.
        
        Args:
            data: Dictionary representation of a schedule
            
        Returns:
            Schedule object
        """
        schedule = cls()
        
        if data.get("created_date"):
            schedule.created_date = datetime.fromisoformat(data["created_date"])
        
        entries_data = data.get("entries", {})
        for entry_id, entry_data in entries_data.items():
            schedule.entries[entry_id] = ScheduleEntry.from_dict(entry_data)
        
        return schedule