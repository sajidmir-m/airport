from enum import Enum
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
import uuid


class LeaveType(Enum):
    """Enum representing different types of leave."""
    VACATION = "Vacation"
    SICK = "Sick"
    PERSONAL = "Personal"
    BEREAVEMENT = "Bereavement"
    MATERNITY = "Maternity"
    PATERNITY = "Paternity"
    UNPAID = "Unpaid"
    COMPENSATORY = "Compensatory"
    STUDY = "Study"
    SABBATICAL = "Sabbatical"
    MEDICAL = "Medical"
    FAMILY = "Family"
    EMERGENCY = "Emergency"
    OTHER = "Other"


class LeaveStatus(Enum):
    """Enum representing different statuses of leave requests."""
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    CANCELLED = "Cancelled"
    COMPLETED = "Completed"
    IN_PROGRESS = "In Progress"


class Leave:
    """Class representing a leave request."""

    def __init__(self, staff_id: str, leave_type: LeaveType, start_date: date, end_date: date,
                 reason: str = None, status: LeaveStatus = LeaveStatus.PENDING):
        """
        Initialize a new leave request.
        
        Args:
            staff_id: ID of the staff member
            leave_type: Type of leave (from LeaveType enum)
            start_date: Start date of the leave
            end_date: End date of the leave
            reason: Reason for the leave
            status: Status of the leave request (from LeaveStatus enum)
        """
        self.leave_id = str(uuid.uuid4())
        self.staff_id = staff_id
        self.leave_type = leave_type
        self.start_date = start_date
        self.end_date = end_date
        self.reason = reason
        self.status = status
        self.created_date = datetime.now()
        self.approver_id = None
        self.approval_date = None
        self.notes = []
        self.attachments = []
        self.half_day = False
        self.half_day_details = {}

    def update_status(self, status: LeaveStatus, approver_id: str = None, 
                     note: str = None) -> None:
        """
        Update the status of the leave request.
        
        Args:
            status: New status (from LeaveStatus enum)
            approver_id: ID of the approver
            note: Note about the status change
        """
        old_status = self.status
        self.status = status
        
        if status in [LeaveStatus.APPROVED, LeaveStatus.REJECTED] and approver_id:
            self.approver_id = approver_id
            self.approval_date = datetime.now()
        
        # Add a note about the status change
        note_text = f"Status changed from {old_status.value} to {status.value}"
        if note:
            note_text += f": {note}"
        
        self.add_note(note_text, approver_id if approver_id else "System")

    def add_note(self, note: str, author: str = "System") -> None:
        """
        Add a note about the leave request.
        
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

    def add_attachment(self, file_name: str, file_path: str, 
                      description: str = None) -> None:
        """
        Add an attachment to the leave request.
        
        Args:
            file_name: Name of the file
            file_path: Path to the file
            description: Description of the attachment
        """
        attachment = {
            "file_name": file_name,
            "file_path": file_path,
            "description": description,
            "uploaded_date": datetime.now()
        }
        self.attachments.append(attachment)

    def set_half_day(self, is_half_day: bool, am_pm: str = None, 
                    dates: List[date] = None) -> None:
        """
        Set the leave as a half-day leave.
        
        Args:
            is_half_day: Whether the leave is a half-day
            am_pm: "AM" or "PM" for which half of the day
            dates: List of dates for which the half-day applies (defaults to all dates)
        """
        self.half_day = is_half_day
        
        if is_half_day:
            self.half_day_details = {
                "am_pm": am_pm,
                "dates": dates or [self.start_date]
            }
        else:
            self.half_day_details = {}

    def get_duration_days(self) -> float:
        """
        Calculate the duration of the leave in days.
        
        Returns:
            Duration in days
        """
        if not self.start_date or not self.end_date:
            return 0.0
        
        delta = (self.end_date - self.start_date).days + 1  # Include both start and end dates
        
        if self.half_day:
            # If it's a half-day leave, adjust the duration
            half_day_dates = self.half_day_details.get("dates", [])
            half_day_count = len(half_day_dates) if half_day_dates else (1 if delta == 1 else delta)
            return delta - (half_day_count * 0.5)
        
        return float(delta)

    def get_working_days(self, weekends: List[int] = None, 
                        holidays: List[date] = None) -> float:
        """
        Calculate the number of working days in the leave period.
        
        Args:
            weekends: List of weekend days (0=Monday, 6=Sunday)
            holidays: List of holiday dates
            
        Returns:
            Number of working days
        """
        if not self.start_date or not self.end_date:
            return 0.0
        
        if not weekends:
            weekends = [5, 6]  # Default to Saturday and Sunday
        
        if not holidays:
            holidays = []
        
        working_days = 0.0
        current_date = self.start_date
        
        while current_date <= self.end_date:
            # Check if it's a working day (not a weekend or holiday)
            if current_date.weekday() not in weekends and current_date not in holidays:
                # Check if it's a half-day
                if self.half_day and current_date in self.half_day_details.get("dates", []):
                    working_days += 0.5
                else:
                    working_days += 1.0
            
            current_date += timedelta(days=1)
        
        return working_days

    def overlaps_with(self, other_leave: 'Leave') -> bool:
        """
        Check if this leave overlaps with another leave.
        
        Args:
            other_leave: Another Leave object
            
        Returns:
            True if the leaves overlap, False otherwise
        """
        # Check if the staff IDs are the same
        if self.staff_id != other_leave.staff_id:
            return False
        
        # Check if the date ranges overlap
        return (self.start_date <= other_leave.end_date and 
                self.end_date >= other_leave.start_date)

    def is_active(self, at_date: date = None) -> bool:
        """
        Check if the leave is active on the specified date.
        
        Args:
            at_date: Date to check (defaults to today)
            
        Returns:
            True if the leave is active, False otherwise
        """
        if not at_date:
            at_date = date.today()
        
        return (self.status == LeaveStatus.APPROVED and 
                self.start_date <= at_date <= self.end_date)

    def to_dict(self) -> Dict:
        """
        Convert the leave object to a dictionary.
        
        Returns:
            Dictionary representation of the leave
        """
        return {
            "leave_id": self.leave_id,
            "staff_id": self.staff_id,
            "leave_type": self.leave_type.value if self.leave_type else None,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "reason": self.reason,
            "status": self.status.value if self.status else None,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "approver_id": self.approver_id,
            "approval_date": self.approval_date.isoformat() if self.approval_date else None,
            "notes": [{
                **note,
                "timestamp": note["timestamp"].isoformat() if note.get("timestamp") else None
            } for note in self.notes],
            "attachments": [{
                **attachment,
                "uploaded_date": attachment["uploaded_date"].isoformat() if attachment.get("uploaded_date") else None
            } for attachment in self.attachments],
            "half_day": self.half_day,
            "half_day_details": {
                **self.half_day_details,
                "dates": [d.isoformat() for d in self.half_day_details.get("dates", [])] if self.half_day_details.get("dates") else None
            } if self.half_day_details else {}
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Leave':
        """
        Create a leave object from a dictionary.
        
        Args:
            data: Dictionary representation of a leave
            
        Returns:
            Leave object
        """
        leave = cls(
            staff_id=data["staff_id"],
            leave_type=LeaveType(data["leave_type"]) if data.get("leave_type") else None,
            start_date=date.fromisoformat(data["start_date"]) if data.get("start_date") else None,
            end_date=date.fromisoformat(data["end_date"]) if data.get("end_date") else None,
            reason=data.get("reason"),
            status=LeaveStatus(data["status"]) if data.get("status") else LeaveStatus.PENDING
        )
        
        leave.leave_id = data["leave_id"]
        leave.created_date = datetime.fromisoformat(data["created_date"]) if data.get("created_date") else None
        leave.approver_id = data.get("approver_id")
        leave.approval_date = datetime.fromisoformat(data["approval_date"]) if data.get("approval_date") else None
        leave.notes = data.get("notes", [])
        leave.attachments = data.get("attachments", [])
        leave.half_day = data.get("half_day", False)
        
        # Handle half_day_details with date conversion
        half_day_details = data.get("half_day_details", {})
        if half_day_details and half_day_details.get("dates"):
            half_day_details["dates"] = [date.fromisoformat(d) for d in half_day_details["dates"]]
        leave.half_day_details = half_day_details
        
        return leave