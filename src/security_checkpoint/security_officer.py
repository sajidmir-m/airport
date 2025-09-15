from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime, date, time, timedelta
import uuid


class OfficerRole(Enum):
    """Roles for security officers."""
    SCREENER = "screener"  # Operates screening equipment
    SUPERVISOR = "supervisor"  # Supervises security operations
    MANAGER = "manager"  # Manages checkpoint operations
    TRAINER = "trainer"  # Trains other officers
    CANINE_HANDLER = "canine_handler"  # Handles security dogs
    BEHAVIOR_DETECTION = "behavior_detection"  # Specializes in behavior detection
    DOCUMENT_CHECKER = "document_checker"  # Checks travel documents
    PATDOWN_SPECIALIST = "patdown_specialist"  # Conducts physical screenings


class OfficerStatus(Enum):
    """Status of security officers."""
    ON_DUTY = "on_duty"  # Currently working
    OFF_DUTY = "off_duty"  # Not currently working
    ON_BREAK = "on_break"  # On a break
    TRAINING = "training"  # In training
    LEAVE = "leave"  # On leave (vacation, sick, etc.)
    SUSPENDED = "suspended"  # Temporarily suspended


class SecurityOfficer:
    """Represents a security officer working at airport checkpoints."""
    
    def __init__(self,
                 officer_id: Optional[str] = None,
                 first_name: str = "",
                 last_name: str = "",
                 badge_number: str = "",
                 role: OfficerRole = OfficerRole.SCREENER,
                 status: OfficerStatus = OfficerStatus.OFF_DUTY):
        """Initialize a security officer.
        
        Args:
            officer_id: Unique identifier for the officer (auto-generated if None)
            first_name: Officer's first name
            last_name: Officer's last name
            badge_number: Officer's badge number
            role: Officer's role
            status: Officer's current status
        """
        self.officer_id = officer_id or str(uuid.uuid4())
        self.first_name = first_name
        self.last_name = last_name
        self.badge_number = badge_number
        self.role = role
        self.status = status
        
        # Work assignment
        self.assigned_checkpoint: Optional[str] = None  # Checkpoint ID
        self.assigned_lane: Optional[str] = None  # Lane ID
        self.current_shift_start: Optional[datetime] = None
        self.current_shift_end: Optional[datetime] = None
        
        # Certifications and skills
        self.certifications: List[Dict[str, Any]] = []  # List of certifications with expiry dates
        self.equipment_qualifications: List[str] = []  # Types of equipment qualified to operate
        self.languages: List[str] = []  # Languages spoken
        self.special_skills: List[str] = []  # Special skills or training
        
        # Performance and history
        self.hire_date: Optional[date] = None
        self.performance_ratings: List[Dict[str, Any]] = []  # Historical performance ratings
        self.incidents: List[Dict[str, Any]] = []  # Security incidents involved in
        self.commendations: List[Dict[str, Any]] = []  # Commendations received
        self.training_history: List[Dict[str, Any]] = []  # Training courses completed
        
        # Schedule and hours
        self.schedule: Dict[str, List[Dict[str, Any]]] = {}  # Weekly schedule
        self.hours_worked_current_week: float = 0.0
        self.hours_worked_current_month: float = 0.0
        self.last_break_time: Optional[datetime] = None
        
        # Contact and personal info
        self.contact_info: Dict[str, str] = {}
        self.emergency_contact: Dict[str, str] = {}
        
        # System tracking
        self.last_updated = datetime.now()
        self.notes: List[Dict[str, Any]] = []
    
    def update_status(self, new_status: OfficerStatus, reason: str = "") -> None:
        """Update the officer's status.
        
        Args:
            new_status: The new status to set
            reason: Reason for the status change
        """
        old_status = self.status
        self.status = new_status
        self.last_updated = datetime.now()
        
        # Track shift start/end times
        if new_status == OfficerStatus.ON_DUTY and old_status != OfficerStatus.ON_DUTY:
            self.current_shift_start = datetime.now()
        elif old_status == OfficerStatus.ON_DUTY and new_status != OfficerStatus.ON_DUTY:
            self.current_shift_end = datetime.now()
            # Calculate hours worked if we have start and end times
            if self.current_shift_start:
                hours_worked = (self.current_shift_end - self.current_shift_start).total_seconds() / 3600
                self.hours_worked_current_week += hours_worked
                self.hours_worked_current_month += hours_worked
        
        # Track break times
        if new_status == OfficerStatus.ON_BREAK:
            self.last_break_time = datetime.now()
        
        # Add a note about the status change
        self.add_note(f"Status changed from {old_status.value} to {new_status.value}: {reason}")
    
    def start_shift(self, checkpoint_id: Optional[str] = None, lane_id: Optional[str] = None) -> None:
        """Start the officer's shift.
        
        Args:
            checkpoint_id: ID of the checkpoint to assign the officer to
            lane_id: ID of the lane to assign the officer to
        """
        self.update_status(OfficerStatus.ON_DUTY, "Shift started")
        
        if checkpoint_id:
            self.assigned_checkpoint = checkpoint_id
        
        if lane_id:
            self.assigned_lane = lane_id
    
    def end_shift(self) -> None:
        """End the officer's shift."""
        self.update_status(OfficerStatus.OFF_DUTY, "Shift ended")
        self.assigned_lane = None
    
    def take_break(self, duration_minutes: int = 15) -> None:
        """Officer takes a break.
        
        Args:
            duration_minutes: Duration of the break in minutes
        """
        self.update_status(OfficerStatus.ON_BREAK, f"{duration_minutes} minute break")
    
    def return_from_break(self) -> None:
        """Officer returns from break."""
        if self.status == OfficerStatus.ON_BREAK:
            self.update_status(OfficerStatus.ON_DUTY, "Returned from break")
    
    def assign_to_checkpoint(self, checkpoint_id: str) -> None:
        """Assign the officer to a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to assign to
        """
        self.assigned_checkpoint = checkpoint_id
        self.last_updated = datetime.now()
        self.add_note(f"Assigned to checkpoint {checkpoint_id}")
    
    def assign_to_lane(self, lane_id: str) -> None:
        """Assign the officer to a security lane.
        
        Args:
            lane_id: ID of the lane to assign to
        """
        self.assigned_lane = lane_id
        self.last_updated = datetime.now()
        self.add_note(f"Assigned to lane {lane_id}")
    
    def unassign(self) -> None:
        """Unassign the officer from current checkpoint and lane."""
        prev_checkpoint = self.assigned_checkpoint
        prev_lane = self.assigned_lane
        
        self.assigned_checkpoint = None
        self.assigned_lane = None
        self.last_updated = datetime.now()
        
        self.add_note(f"Unassigned from checkpoint {prev_checkpoint} and lane {prev_lane}")
    
    def add_certification(self, certification_name: str, expiry_date: date, 
                          issuing_authority: str = "") -> None:
        """Add a certification for the officer.
        
        Args:
            certification_name: Name of the certification
            expiry_date: Expiration date of the certification
            issuing_authority: Authority that issued the certification
        """
        self.certifications.append({
            "name": certification_name,
            "expiry_date": expiry_date.isoformat(),
            "issuing_authority": issuing_authority,
            "date_added": datetime.now().isoformat()
        })
        self.last_updated = datetime.now()
    
    def add_equipment_qualification(self, equipment_type: str) -> None:
        """Add equipment qualification for the officer.
        
        Args:
            equipment_type: Type of equipment the officer is qualified to operate
        """
        if equipment_type not in self.equipment_qualifications:
            self.equipment_qualifications.append(equipment_type)
            self.last_updated = datetime.now()
            self.add_note(f"Added equipment qualification: {equipment_type}")
    
    def add_language(self, language: str) -> None:
        """Add a language the officer speaks.
        
        Args:
            language: Language name
        """
        if language not in self.languages:
            self.languages.append(language)
            self.last_updated = datetime.now()
    
    def add_special_skill(self, skill: str) -> None:
        """Add a special skill for the officer.
        
        Args:
            skill: Special skill or training
        """
        if skill not in self.special_skills:
            self.special_skills.append(skill)
            self.last_updated = datetime.now()
    
    def add_performance_rating(self, rating: float, evaluator: str, 
                               comments: str = "") -> None:
        """Add a performance rating for the officer.
        
        Args:
            rating: Performance rating (typically 1-5)
            evaluator: Person who evaluated the officer
            comments: Comments about the performance
        """
        self.performance_ratings.append({
            "rating": rating,
            "evaluator": evaluator,
            "comments": comments,
            "date": datetime.now().isoformat()
        })
        self.last_updated = datetime.now()
    
    def record_incident(self, incident_type: str, description: str, 
                        severity: str = "low") -> None:
        """Record a security incident involving the officer.
        
        Args:
            incident_type: Type of incident
            description: Description of what happened
            severity: Severity level (low, medium, high)
        """
        self.incidents.append({
            "type": incident_type,
            "description": description,
            "severity": severity,
            "date": datetime.now().isoformat()
        })
        self.last_updated = datetime.now()
        self.add_note(f"Incident recorded: {incident_type} - {severity} severity")
    
    def add_commendation(self, title: str, description: str, 
                         awarded_by: str = "") -> None:
        """Add a commendation for the officer.
        
        Args:
            title: Title of the commendation
            description: Description of the commendation
            awarded_by: Person or entity that awarded the commendation
        """
        self.commendations.append({
            "title": title,
            "description": description,
            "awarded_by": awarded_by,
            "date": datetime.now().isoformat()
        })
        self.last_updated = datetime.now()
        self.add_note(f"Commendation added: {title}")
    
    def add_training(self, course_name: str, completion_date: date, 
                     score: Optional[float] = None) -> None:
        """Add completed training for the officer.
        
        Args:
            course_name: Name of the training course
            completion_date: Date the training was completed
            score: Score achieved in the training (if applicable)
        """
        self.training_history.append({
            "course_name": course_name,
            "completion_date": completion_date.isoformat(),
            "score": score,
            "date_added": datetime.now().isoformat()
        })
        self.last_updated = datetime.now()
        self.add_note(f"Training completed: {course_name}")
    
    def schedule_shift(self, day_of_week: str, start_time: time, 
                       end_time: time, checkpoint_id: Optional[str] = None) -> None:
        """Schedule a regular shift for the officer.
        
        Args:
            day_of_week: Day of the week (Monday, Tuesday, etc.)
            start_time: Start time of the shift
            end_time: End time of the shift
            checkpoint_id: ID of the checkpoint for this shift
        """
        if day_of_week not in self.schedule:
            self.schedule[day_of_week] = []
        
        self.schedule[day_of_week].append({
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "checkpoint_id": checkpoint_id
        })
        
        self.last_updated = datetime.now()
    
    def clear_schedule(self) -> None:
        """Clear the officer's schedule."""
        self.schedule = {}
        self.last_updated = datetime.now()
        self.add_note("Schedule cleared")
    
    def reset_hours_worked(self) -> None:
        """Reset the hours worked counters."""
        self.hours_worked_current_week = 0.0
        self.hours_worked_current_month = 0.0
        self.last_updated = datetime.now()
    
    def update_contact_info(self, contact_type: str, value: str) -> None:
        """Update contact information for the officer.
        
        Args:
            contact_type: Type of contact info (phone, email, address, etc.)
            value: Contact information value
        """
        self.contact_info[contact_type] = value
        self.last_updated = datetime.now()
    
    def update_emergency_contact(self, name: str, relationship: str, 
                                 phone: str, email: str = "") -> None:
        """Update emergency contact information.
        
        Args:
            name: Name of emergency contact
            relationship: Relationship to the officer
            phone: Phone number of emergency contact
            email: Email of emergency contact
        """
        self.emergency_contact = {
            "name": name,
            "relationship": relationship,
            "phone": phone,
            "email": email
        }
        self.last_updated = datetime.now()
    
    def set_hire_date(self, hire_date: date) -> None:
        """Set the officer's hire date.
        
        Args:
            hire_date: Date the officer was hired
        """
        self.hire_date = hire_date
        self.last_updated = datetime.now()
    
    def add_note(self, note: str) -> None:
        """Add a note about the officer.
        
        Args:
            note: The note text to add
        """
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "note": note
        })
    
    def get_years_of_service(self) -> Optional[float]:
        """Calculate years of service for the officer.
        
        Returns:
            Years of service as a float, or None if hire date not set
        """
        if not self.hire_date:
            return None
        
        delta = datetime.now().date() - self.hire_date
        return delta.days / 365.25  # Account for leap years
    
    def get_average_performance_rating(self) -> Optional[float]:
        """Calculate the average performance rating for the officer.
        
        Returns:
            Average rating, or None if no ratings
        """
        if not self.performance_ratings:
            return None
        
        total = sum(rating["rating"] for rating in self.performance_ratings)
        return total / len(self.performance_ratings)
    
    def has_expired_certifications(self) -> List[Dict[str, Any]]:
        """Check for expired certifications.
        
        Returns:
            List of expired certifications
        """
        today = datetime.now().date()
        expired = []
        
        for cert in self.certifications:
            try:
                expiry = date.fromisoformat(cert["expiry_date"])
                if expiry < today:
                    expired.append(cert)
            except (ValueError, TypeError):
                # Handle invalid date format
                pass
        
        return expired
    
    def get_upcoming_shifts(self, days: int = 7) -> List[Dict[str, Any]]:
        """Get upcoming shifts for the officer.
        
        Args:
            days: Number of days to look ahead
            
        Returns:
            List of upcoming shifts
        """
        today = datetime.now().date()
        upcoming_shifts = []
        
        for i in range(days):
            check_date = today + timedelta(days=i)
            day_name = check_date.strftime("%A")
            
            if day_name in self.schedule:
                for shift in self.schedule[day_name]:
                    try:
                        start = time.fromisoformat(shift["start_time"])
                        end = time.fromisoformat(shift["end_time"])
                        
                        shift_info = {
                            "date": check_date.isoformat(),
                            "day": day_name,
                            "start_time": start.isoformat(),
                            "end_time": end.isoformat(),
                            "checkpoint_id": shift.get("checkpoint_id")
                        }
                        
                        upcoming_shifts.append(shift_info)
                    except (ValueError, TypeError):
                        # Handle invalid time format
                        pass
        
        return upcoming_shifts
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the security officer to a dictionary representation.
        
        Returns:
            Dictionary representation of the security officer
        """
        return {
            "officer_id": self.officer_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "badge_number": self.badge_number,
            "role": self.role.value,
            "status": self.status.value,
            "assigned_checkpoint": self.assigned_checkpoint,
            "assigned_lane": self.assigned_lane,
            "current_shift_start": self.current_shift_start.isoformat() if self.current_shift_start else None,
            "current_shift_end": self.current_shift_end.isoformat() if self.current_shift_end else None,
            "certifications": self.certifications,
            "equipment_qualifications": self.equipment_qualifications,
            "languages": self.languages,
            "special_skills": self.special_skills,
            "hire_date": self.hire_date.isoformat() if self.hire_date else None,
            "performance_ratings": self.performance_ratings,
            "incidents": self.incidents,
            "commendations": self.commendations,
            "training_history": self.training_history,
            "schedule": self.schedule,
            "hours_worked_current_week": self.hours_worked_current_week,
            "hours_worked_current_month": self.hours_worked_current_month,
            "last_break_time": self.last_break_time.isoformat() if self.last_break_time else None,
            "contact_info": self.contact_info,
            "emergency_contact": self.emergency_contact,
            "last_updated": self.last_updated.isoformat(),
            "notes": self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SecurityOfficer':
        """Create a security officer from a dictionary representation.
        
        Args:
            data: Dictionary representation of a security officer
            
        Returns:
            SecurityOfficer object
        """
        officer = cls(
            officer_id=data.get("officer_id"),
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
            badge_number=data.get("badge_number", ""),
            role=OfficerRole(data.get("role", OfficerRole.SCREENER.value)),
            status=OfficerStatus(data.get("status", OfficerStatus.OFF_DUTY.value))
        )
        
        # Set work assignment
        officer.assigned_checkpoint = data.get("assigned_checkpoint")
        officer.assigned_lane = data.get("assigned_lane")
        
        if "current_shift_start" in data and data["current_shift_start"]:
            try:
                officer.current_shift_start = datetime.fromisoformat(data["current_shift_start"])
            except (ValueError, TypeError):
                officer.current_shift_start = None
        
        if "current_shift_end" in data and data["current_shift_end"]:
            try:
                officer.current_shift_end = datetime.fromisoformat(data["current_shift_end"])
            except (ValueError, TypeError):
                officer.current_shift_end = None
        
        # Set certifications and skills
        officer.certifications = data.get("certifications", [])
        officer.equipment_qualifications = data.get("equipment_qualifications", [])
        officer.languages = data.get("languages", [])
        officer.special_skills = data.get("special_skills", [])
        
        # Set performance and history
        if "hire_date" in data and data["hire_date"]:
            try:
                officer.hire_date = date.fromisoformat(data["hire_date"])
            except (ValueError, TypeError):
                officer.hire_date = None
        
        officer.performance_ratings = data.get("performance_ratings", [])
        officer.incidents = data.get("incidents", [])
        officer.commendations = data.get("commendations", [])
        officer.training_history = data.get("training_history", [])
        
        # Set schedule and hours
        officer.schedule = data.get("schedule", {})
        officer.hours_worked_current_week = data.get("hours_worked_current_week", 0.0)
        officer.hours_worked_current_month = data.get("hours_worked_current_month", 0.0)
        
        if "last_break_time" in data and data["last_break_time"]:
            try:
                officer.last_break_time = datetime.fromisoformat(data["last_break_time"])
            except (ValueError, TypeError):
                officer.last_break_time = None
        
        # Set contact and personal info
        officer.contact_info = data.get("contact_info", {})
        officer.emergency_contact = data.get("emergency_contact", {})
        
        # Set system tracking
        if "last_updated" in data:
            try:
                officer.last_updated = datetime.fromisoformat(data["last_updated"])
            except (ValueError, TypeError):
                officer.last_updated = datetime.now()
        
        officer.notes = data.get("notes", [])
        
        return officer
    
    def __str__(self) -> str:
        """String representation of the security officer.
        
        Returns:
            String representation
        """
        return f"{self.first_name} {self.last_name} ({self.badge_number}): {self.role.value}, {self.status.value}"