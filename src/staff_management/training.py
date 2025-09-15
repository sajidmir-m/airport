from enum import Enum
from datetime import datetime, date, timedelta
from typing import Dict, List, Optional
import uuid


class TrainingStatus(Enum):
    """Enum representing different statuses of training."""
    SCHEDULED = "Scheduled"
    IN_PROGRESS = "In Progress"
    COMPLETED = "Completed"
    FAILED = "Failed"
    CANCELLED = "Cancelled"
    EXPIRED = "Expired"
    PENDING_CERTIFICATION = "Pending Certification"


class Training:
    """Class representing a training record for a staff member."""

    def __init__(self, staff_id: str, training_name: str, training_type: str,
                 start_date: date = None, end_date: date = None,
                 status: TrainingStatus = TrainingStatus.SCHEDULED):
        """
        Initialize a new training record.
        
        Args:
            staff_id: ID of the staff member
            training_name: Name of the training
            training_type: Type of training (e.g., Safety, Technical, Soft Skills)
            start_date: Start date of the training
            end_date: End date of the training
            status: Status of the training (from TrainingStatus enum)
        """
        self.training_id = str(uuid.uuid4())
        self.staff_id = staff_id
        self.training_name = training_name
        self.training_type = training_type
        self.start_date = start_date
        self.end_date = end_date
        self.status = status
        self.created_date = datetime.now()
        self.last_modified = self.created_date
        
        # Training details
        self.description = ""
        self.provider = ""
        self.location = ""
        self.instructor = ""
        self.cost = 0.0
        self.duration_hours = 0.0
        self.is_mandatory = False
        self.is_certification = False
        self.certification_id = None
        self.certification_expiry = None
        
        # Completion details
        self.completion_date = None
        self.score = None
        self.passed = None
        self.certificate_url = None
        self.feedback = ""
        
        # Additional information
        self.prerequisites = []
        self.materials = []
        self.notes = []
        self.attachments = []

    def update_status(self, status: TrainingStatus) -> None:
        """
        Update the status of the training.
        
        Args:
            status: New status (from TrainingStatus enum)
        """
        old_status = self.status
        self.status = status
        self.last_modified = datetime.now()
        
        # Add a note about the status change
        note_text = f"Status changed from {old_status.value} to {status.value}"
        self.add_note(note_text)
        
        # If status is completed, set completion date to today if not already set
        if status == TrainingStatus.COMPLETED and not self.completion_date:
            self.completion_date = date.today()

    def set_training_details(self, description: str = None, provider: str = None,
                           location: str = None, instructor: str = None,
                           cost: float = None, duration_hours: float = None,
                           is_mandatory: bool = None, is_certification: bool = None) -> None:
        """
        Set the details of the training.
        
        Args:
            description: Description of the training
            provider: Training provider
            location: Training location
            instructor: Training instructor
            cost: Training cost
            duration_hours: Training duration in hours
            is_mandatory: Whether the training is mandatory
            is_certification: Whether the training leads to a certification
        """
        if description is not None:
            self.description = description
        if provider is not None:
            self.provider = provider
        if location is not None:
            self.location = location
        if instructor is not None:
            self.instructor = instructor
        if cost is not None:
            self.cost = cost
        if duration_hours is not None:
            self.duration_hours = duration_hours
        if is_mandatory is not None:
            self.is_mandatory = is_mandatory
        if is_certification is not None:
            self.is_certification = is_certification
        
        self.last_modified = datetime.now()

    def set_certification_details(self, certification_id: str = None,
                                certification_expiry: date = None) -> None:
        """
        Set the certification details of the training.
        
        Args:
            certification_id: ID of the certification
            certification_expiry: Expiry date of the certification
        """
        if certification_id is not None:
            self.certification_id = certification_id
        if certification_expiry is not None:
            self.certification_expiry = certification_expiry
        
        self.is_certification = True
        self.last_modified = datetime.now()

    def complete_training(self, completion_date: date = None, score: float = None,
                        passed: bool = None, certificate_url: str = None,
                        feedback: str = None) -> None:
        """
        Mark the training as completed and set completion details.
        
        Args:
            completion_date: Date of completion
            score: Score achieved
            passed: Whether the training was passed
            certificate_url: URL to the certificate
            feedback: Feedback on the training
        """
        self.status = TrainingStatus.COMPLETED
        self.completion_date = completion_date or date.today()
        
        if score is not None:
            self.score = score
        if passed is not None:
            self.passed = passed
        if certificate_url is not None:
            self.certificate_url = certificate_url
        if feedback is not None:
            self.feedback = feedback
        
        self.last_modified = datetime.now()
        self.add_note(f"Training completed on {self.completion_date.isoformat()}")

    def add_prerequisite(self, prerequisite: str) -> None:
        """
        Add a prerequisite for the training.
        
        Args:
            prerequisite: Prerequisite description
        """
        self.prerequisites.append(prerequisite)
        self.last_modified = datetime.now()

    def add_material(self, material_name: str, material_url: str = None) -> None:
        """
        Add a training material.
        
        Args:
            material_name: Name of the material
            material_url: URL to the material
        """
        material = {
            "name": material_name,
            "url": material_url
        }
        self.materials.append(material)
        self.last_modified = datetime.now()

    def add_note(self, note: str, author: str = "System") -> None:
        """
        Add a note about the training.
        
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
        self.last_modified = datetime.now()

    def add_attachment(self, file_name: str, file_path: str, 
                      description: str = None) -> None:
        """
        Add an attachment to the training record.
        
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
        self.last_modified = datetime.now()

    def is_expired(self, at_date: date = None) -> bool:
        """
        Check if the certification is expired.
        
        Args:
            at_date: Date to check (defaults to today)
            
        Returns:
            True if the certification is expired, False otherwise
        """
        if not self.is_certification or not self.certification_expiry:
            return False
        
        check_date = at_date or date.today()
        return check_date > self.certification_expiry

    def days_until_expiry(self, at_date: date = None) -> Optional[int]:
        """
        Calculate the number of days until the certification expires.
        
        Args:
            at_date: Date to check from (defaults to today)
            
        Returns:
            Number of days until expiry, or None if not applicable
        """
        if not self.is_certification or not self.certification_expiry:
            return None
        
        check_date = at_date or date.today()
        delta = (self.certification_expiry - check_date).days
        return delta

    def is_due_for_renewal(self, days_threshold: int = 30, 
                         at_date: date = None) -> bool:
        """
        Check if the certification is due for renewal.
        
        Args:
            days_threshold: Number of days before expiry to consider due for renewal
            at_date: Date to check from (defaults to today)
            
        Returns:
            True if the certification is due for renewal, False otherwise
        """
        days = self.days_until_expiry(at_date)
        if days is None:
            return False
        
        return 0 <= days <= days_threshold

    def to_dict(self) -> Dict:
        """
        Convert the training object to a dictionary.
        
        Returns:
            Dictionary representation of the training
        """
        return {
            "training_id": self.training_id,
            "staff_id": self.staff_id,
            "training_name": self.training_name,
            "training_type": self.training_type,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "status": self.status.value if self.status else None,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "last_modified": self.last_modified.isoformat() if self.last_modified else None,
            "description": self.description,
            "provider": self.provider,
            "location": self.location,
            "instructor": self.instructor,
            "cost": self.cost,
            "duration_hours": self.duration_hours,
            "is_mandatory": self.is_mandatory,
            "is_certification": self.is_certification,
            "certification_id": self.certification_id,
            "certification_expiry": self.certification_expiry.isoformat() if self.certification_expiry else None,
            "completion_date": self.completion_date.isoformat() if self.completion_date else None,
            "score": self.score,
            "passed": self.passed,
            "certificate_url": self.certificate_url,
            "feedback": self.feedback,
            "prerequisites": self.prerequisites,
            "materials": self.materials,
            "notes": [{
                **note,
                "timestamp": note["timestamp"].isoformat() if note.get("timestamp") else None
            } for note in self.notes],
            "attachments": [{
                **attachment,
                "uploaded_date": attachment["uploaded_date"].isoformat() if attachment.get("uploaded_date") else None
            } for attachment in self.attachments]
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Training':
        """
        Create a training object from a dictionary.
        
        Args:
            data: Dictionary representation of a training
            
        Returns:
            Training object
        """
        training = cls(
            staff_id=data["staff_id"],
            training_name=data["training_name"],
            training_type=data["training_type"],
            start_date=date.fromisoformat(data["start_date"]) if data.get("start_date") else None,
            end_date=date.fromisoformat(data["end_date"]) if data.get("end_date") else None,
            status=TrainingStatus(data["status"]) if data.get("status") else TrainingStatus.SCHEDULED
        )
        
        training.training_id = data["training_id"]
        training.created_date = datetime.fromisoformat(data["created_date"]) if data.get("created_date") else None
        training.last_modified = datetime.fromisoformat(data["last_modified"]) if data.get("last_modified") else None
        training.description = data.get("description", "")
        training.provider = data.get("provider", "")
        training.location = data.get("location", "")
        training.instructor = data.get("instructor", "")
        training.cost = data.get("cost", 0.0)
        training.duration_hours = data.get("duration_hours", 0.0)
        training.is_mandatory = data.get("is_mandatory", False)
        training.is_certification = data.get("is_certification", False)
        training.certification_id = data.get("certification_id")
        training.certification_expiry = date.fromisoformat(data["certification_expiry"]) if data.get("certification_expiry") else None
        training.completion_date = date.fromisoformat(data["completion_date"]) if data.get("completion_date") else None
        training.score = data.get("score")
        training.passed = data.get("passed")
        training.certificate_url = data.get("certificate_url")
        training.feedback = data.get("feedback", "")
        training.prerequisites = data.get("prerequisites", [])
        training.materials = data.get("materials", [])
        
        # Convert notes with timestamps
        training.notes = []
        for note in data.get("notes", []):
            note_copy = dict(note)  # Create a copy to avoid modifying the original
            if "timestamp" in note_copy and note_copy["timestamp"]:
                note_copy["timestamp"] = datetime.fromisoformat(note_copy["timestamp"])
            training.notes.append(note_copy)
        
        # Convert attachments with dates
        training.attachments = []
        for attachment in data.get("attachments", []):
            attachment_copy = dict(attachment)  # Create a copy to avoid modifying the original
            if "uploaded_date" in attachment_copy and attachment_copy["uploaded_date"]:
                attachment_copy["uploaded_date"] = datetime.fromisoformat(attachment_copy["uploaded_date"])
            training.attachments.append(attachment_copy)
        
        return training