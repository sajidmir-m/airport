from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid


class SecurityEventType(Enum):
    """Types of security events."""
    PASSENGER_SCREENING = "passenger_screening"  # Passenger screening event
    BAGGAGE_SCREENING = "baggage_screening"  # Baggage screening event
    PROHIBITED_ITEM = "prohibited_item"  # Prohibited item found
    SECURITY_BREACH = "security_breach"  # Security breach
    EQUIPMENT_FAILURE = "equipment_failure"  # Equipment failure
    OFFICER_INCIDENT = "officer_incident"  # Incident involving security officer
    PASSENGER_INCIDENT = "passenger_incident"  # Incident involving passenger
    EMERGENCY = "emergency"  # Emergency situation
    DRILL = "drill"  # Security drill or exercise
    SYSTEM_ALERT = "system_alert"  # System-generated alert


class ScreeningType(Enum):
    """Types of security screenings."""
    STANDARD = "standard"  # Standard screening
    ENHANCED = "enhanced"  # Enhanced screening
    RANDOM = "random"  # Random additional screening
    TARGETED = "targeted"  # Targeted screening based on risk assessment
    EXPEDITED = "expedited"  # Expedited screening for trusted travelers


class ScreeningResult(Enum):
    """Results of security screenings."""
    PASS = "pass"  # Screening passed, no issues
    FAIL = "fail"  # Screening failed, issues found
    INCONCLUSIVE = "inconclusive"  # Screening results inconclusive
    MANUAL_CHECK = "manual_check"  # Requires manual check
    REFERRED = "referred"  # Referred for additional screening


class BaggageScreeningResult(Enum):
    """Results of baggage screenings."""
    CLEAR = "clear"  # No prohibited items found
    PROHIBITED_ITEM = "prohibited_item"  # Prohibited item found
    SUSPICIOUS = "suspicious"  # Suspicious item found
    REQUIRES_MANUAL_INSPECTION = "requires_manual_inspection"  # Requires manual inspection
    UNATTENDED = "unattended"  # Unattended baggage


class SecurityEvent:
    """Represents a security event at an airport checkpoint."""
    
    def __init__(self,
                 event_id: Optional[str] = None,
                 event_type: SecurityEventType = SecurityEventType.SYSTEM_ALERT,
                 checkpoint_id: Optional[str] = None,
                 lane_id: Optional[str] = None,
                 timestamp: Optional[datetime] = None,
                 severity: str = "low"):
        """Initialize a security event.
        
        Args:
            event_id: Unique identifier for the event (auto-generated if None)
            event_type: Type of security event
            checkpoint_id: ID of the checkpoint where the event occurred
            lane_id: ID of the lane where the event occurred
            timestamp: Time when the event occurred (defaults to now)
            severity: Severity level of the event (low, medium, high)
        """
        self.event_id = event_id or str(uuid.uuid4())
        self.event_type = event_type
        self.checkpoint_id = checkpoint_id
        self.lane_id = lane_id
        self.timestamp = timestamp or datetime.now()
        self.severity = severity
        
        # Event details
        self.description: str = ""
        self.status: str = "open"  # open, in_progress, resolved, closed
        self.resolution: str = ""
        self.resolution_time: Optional[datetime] = None
        
        # Related entities
        self.passenger_id: Optional[str] = None
        self.baggage_id: Optional[str] = None
        self.flight_id: Optional[str] = None
        self.officer_ids: List[str] = []  # IDs of officers involved
        self.equipment_ids: List[str] = []  # IDs of equipment involved
        
        # Additional data
        self.metadata: Dict[str, Any] = {}
        self.attachments: List[Dict[str, Any]] = []  # Images, reports, etc.
        self.notes: List[Dict[str, Any]] = []
    
    def set_description(self, description: str) -> None:
        """Set the description of the event.
        
        Args:
            description: Detailed description of the event
        """
        self.description = description
    
    def update_status(self, new_status: str, note: str = "") -> None:
        """Update the status of the event.
        
        Args:
            new_status: New status (open, in_progress, resolved, closed)
            note: Note about the status change
        """
        if new_status not in ["open", "in_progress", "resolved", "closed"]:
            raise ValueError(f"Invalid status: {new_status}")
        
        old_status = self.status
        self.status = new_status
        
        if note:
            self.add_note(f"Status changed from {old_status} to {new_status}: {note}")
        else:
            self.add_note(f"Status changed from {old_status} to {new_status}")
    
    def resolve(self, resolution: str) -> None:
        """Resolve the security event.
        
        Args:
            resolution: Description of how the event was resolved
        """
        self.resolution = resolution
        self.resolution_time = datetime.now()
        self.update_status("resolved", f"Event resolved: {resolution}")
    
    def close(self, reason: str = "") -> None:
        """Close the security event.
        
        Args:
            reason: Reason for closing the event
        """
        if not self.resolution:
            self.resolution = "Closed without specific resolution"
        
        if not self.resolution_time:
            self.resolution_time = datetime.now()
        
        self.update_status("closed", f"Event closed: {reason}")
    
    def add_officer(self, officer_id: str) -> None:
        """Add an officer involved in the event.
        
        Args:
            officer_id: ID of the officer
        """
        if officer_id not in self.officer_ids:
            self.officer_ids.append(officer_id)
    
    def add_equipment(self, equipment_id: str) -> None:
        """Add equipment involved in the event.
        
        Args:
            equipment_id: ID of the equipment
        """
        if equipment_id not in self.equipment_ids:
            self.equipment_ids.append(equipment_id)
    
    def set_passenger(self, passenger_id: str) -> None:
        """Set the passenger involved in the event.
        
        Args:
            passenger_id: ID of the passenger
        """
        self.passenger_id = passenger_id
    
    def set_baggage(self, baggage_id: str) -> None:
        """Set the baggage involved in the event.
        
        Args:
            baggage_id: ID of the baggage
        """
        self.baggage_id = baggage_id
    
    def set_flight(self, flight_id: str) -> None:
        """Set the flight related to the event.
        
        Args:
            flight_id: ID of the flight
        """
        self.flight_id = flight_id
    
    def add_metadata(self, key: str, value: Any) -> None:
        """Add metadata to the event.
        
        Args:
            key: Metadata key
            value: Metadata value
        """
        self.metadata[key] = value
    
    def add_attachment(self, attachment_type: str, content: Any, 
                       description: str = "") -> None:
        """Add an attachment to the event.
        
        Args:
            attachment_type: Type of attachment (image, report, etc.)
            content: Content or reference to the attachment
            description: Description of the attachment
        """
        self.attachments.append({
            "type": attachment_type,
            "content": content,
            "description": description,
            "timestamp": datetime.now().isoformat()
        })
    
    def add_note(self, note: str) -> None:
        """Add a note to the event.
        
        Args:
            note: Note text
        """
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "note": note
        })
    
    def get_duration(self) -> Optional[float]:
        """Get the duration of the event in minutes.
        
        Returns:
            Duration in minutes, or None if event is still open
        """
        if not self.resolution_time:
            return None
        
        delta = self.resolution_time - self.timestamp
        return delta.total_seconds() / 60
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the security event to a dictionary representation.
        
        Returns:
            Dictionary representation of the security event
        """
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "checkpoint_id": self.checkpoint_id,
            "lane_id": self.lane_id,
            "timestamp": self.timestamp.isoformat(),
            "severity": self.severity,
            "description": self.description,
            "status": self.status,
            "resolution": self.resolution,
            "resolution_time": self.resolution_time.isoformat() if self.resolution_time else None,
            "passenger_id": self.passenger_id,
            "baggage_id": self.baggage_id,
            "flight_id": self.flight_id,
            "officer_ids": self.officer_ids,
            "equipment_ids": self.equipment_ids,
            "metadata": self.metadata,
            "attachments": self.attachments,
            "notes": self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SecurityEvent':
        """Create a security event from a dictionary representation.
        
        Args:
            data: Dictionary representation of a security event
            
        Returns:
            SecurityEvent object
        """
        # Create event with basic properties
        event = cls(
            event_id=data.get("event_id"),
            event_type=SecurityEventType(data.get("event_type", SecurityEventType.SYSTEM_ALERT.value)),
            checkpoint_id=data.get("checkpoint_id"),
            lane_id=data.get("lane_id"),
            severity=data.get("severity", "low")
        )
        
        # Set timestamp
        if "timestamp" in data:
            try:
                event.timestamp = datetime.fromisoformat(data["timestamp"])
            except (ValueError, TypeError):
                event.timestamp = datetime.now()
        
        # Set event details
        event.description = data.get("description", "")
        event.status = data.get("status", "open")
        event.resolution = data.get("resolution", "")
        
        if "resolution_time" in data and data["resolution_time"]:
            try:
                event.resolution_time = datetime.fromisoformat(data["resolution_time"])
            except (ValueError, TypeError):
                event.resolution_time = None
        
        # Set related entities
        event.passenger_id = data.get("passenger_id")
        event.baggage_id = data.get("baggage_id")
        event.flight_id = data.get("flight_id")
        event.officer_ids = data.get("officer_ids", [])
        event.equipment_ids = data.get("equipment_ids", [])
        
        # Set additional data
        event.metadata = data.get("metadata", {})
        event.attachments = data.get("attachments", [])
        event.notes = data.get("notes", [])
        
        return event
    
    def __str__(self) -> str:
        """String representation of the security event.
        
        Returns:
            String representation
        """
        return f"Event {self.event_id}: {self.event_type.value}, {self.severity} severity, {self.status}"


class PassengerScreening:
    """Represents a passenger screening event at a security checkpoint."""
    
    def __init__(self,
                 screening_id: Optional[str] = None,
                 passenger_id: str = "",
                 checkpoint_id: str = "",
                 lane_id: Optional[str] = None,
                 screening_type: ScreeningType = ScreeningType.STANDARD,
                 timestamp: Optional[datetime] = None):
        """Initialize a passenger screening event.
        
        Args:
            screening_id: Unique identifier for the screening (auto-generated if None)
            passenger_id: ID of the passenger being screened
            checkpoint_id: ID of the checkpoint where screening occurred
            lane_id: ID of the lane where screening occurred
            screening_type: Type of screening performed
            timestamp: Time when screening occurred (defaults to now)
        """
        self.screening_id = screening_id or str(uuid.uuid4())
        self.passenger_id = passenger_id
        self.checkpoint_id = checkpoint_id
        self.lane_id = lane_id
        self.screening_type = screening_type
        self.timestamp = timestamp or datetime.now()
        
        # Screening details
        self.result: ScreeningResult = ScreeningResult.INCONCLUSIVE
        self.duration: float = 0.0  # Duration in seconds
        self.officer_ids: List[str] = []  # IDs of officers involved
        self.equipment_ids: List[str] = []  # IDs of equipment used
        
        # Additional screening information
        self.additional_screening_required: bool = False
        self.additional_screening_reason: str = ""
        self.prohibited_items_found: List[Dict[str, Any]] = []
        self.notes: List[Dict[str, Any]] = []
        
        # Related information
        self.flight_id: Optional[str] = None
        self.baggage_ids: List[str] = []  # IDs of associated baggage
        
        # Security event reference (if an incident occurred)
        self.security_event_id: Optional[str] = None
    
    def complete_screening(self, result: ScreeningResult, duration: float) -> None:
        """Complete the passenger screening with results.
        
        Args:
            result: Result of the screening
            duration: Duration of the screening in seconds
        """
        self.result = result
        self.duration = duration
        
        # Add a note about the completion
        self.add_note(f"Screening completed with result: {result.value}")
    
    def require_additional_screening(self, reason: str) -> None:
        """Mark that additional screening is required.
        
        Args:
            reason: Reason for additional screening
        """
        self.additional_screening_required = True
        self.additional_screening_reason = reason
        self.add_note(f"Additional screening required: {reason}")
    
    def add_prohibited_item(self, item_type: str, description: str, 
                            action_taken: str) -> None:
        """Add a prohibited item found during screening.
        
        Args:
            item_type: Type of prohibited item
            description: Description of the item
            action_taken: Action taken regarding the item
        """
        self.prohibited_items_found.append({
            "item_type": item_type,
            "description": description,
            "action_taken": action_taken,
            "timestamp": datetime.now().isoformat()
        })
        
        self.add_note(f"Prohibited item found: {item_type} - {description}")
    
    def add_officer(self, officer_id: str) -> None:
        """Add an officer involved in the screening.
        
        Args:
            officer_id: ID of the officer
        """
        if officer_id not in self.officer_ids:
            self.officer_ids.append(officer_id)
    
    def add_equipment(self, equipment_id: str) -> None:
        """Add equipment used in the screening.
        
        Args:
            equipment_id: ID of the equipment
        """
        if equipment_id not in self.equipment_ids:
            self.equipment_ids.append(equipment_id)
    
    def add_baggage(self, baggage_id: str) -> None:
        """Add associated baggage to the screening.
        
        Args:
            baggage_id: ID of the baggage
        """
        if baggage_id not in self.baggage_ids:
            self.baggage_ids.append(baggage_id)
    
    def set_flight(self, flight_id: str) -> None:
        """Set the flight associated with the passenger.
        
        Args:
            flight_id: ID of the flight
        """
        self.flight_id = flight_id
    
    def link_security_event(self, event_id: str) -> None:
        """Link a security event to this screening.
        
        Args:
            event_id: ID of the security event
        """
        self.security_event_id = event_id
        self.add_note(f"Linked to security event: {event_id}")
    
    def add_note(self, note: str) -> None:
        """Add a note to the screening.
        
        Args:
            note: Note text
        """
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "note": note
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the passenger screening to a dictionary representation.
        
        Returns:
            Dictionary representation of the passenger screening
        """
        return {
            "screening_id": self.screening_id,
            "passenger_id": self.passenger_id,
            "checkpoint_id": self.checkpoint_id,
            "lane_id": self.lane_id,
            "screening_type": self.screening_type.value,
            "timestamp": self.timestamp.isoformat(),
            "result": self.result.value,
            "duration": self.duration,
            "officer_ids": self.officer_ids,
            "equipment_ids": self.equipment_ids,
            "additional_screening_required": self.additional_screening_required,
            "additional_screening_reason": self.additional_screening_reason,
            "prohibited_items_found": self.prohibited_items_found,
            "notes": self.notes,
            "flight_id": self.flight_id,
            "baggage_ids": self.baggage_ids,
            "security_event_id": self.security_event_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PassengerScreening':
        """Create a passenger screening from a dictionary representation.
        
        Args:
            data: Dictionary representation of a passenger screening
            
        Returns:
            PassengerScreening object
        """
        # Create screening with basic properties
        screening = cls(
            screening_id=data.get("screening_id"),
            passenger_id=data.get("passenger_id", ""),
            checkpoint_id=data.get("checkpoint_id", ""),
            lane_id=data.get("lane_id"),
            screening_type=ScreeningType(data.get("screening_type", ScreeningType.STANDARD.value))
        )
        
        # Set timestamp
        if "timestamp" in data:
            try:
                screening.timestamp = datetime.fromisoformat(data["timestamp"])
            except (ValueError, TypeError):
                screening.timestamp = datetime.now()
        
        # Set screening details
        screening.result = ScreeningResult(data.get("result", ScreeningResult.INCONCLUSIVE.value))
        screening.duration = data.get("duration", 0.0)
        screening.officer_ids = data.get("officer_ids", [])
        screening.equipment_ids = data.get("equipment_ids", [])
        
        # Set additional screening information
        screening.additional_screening_required = data.get("additional_screening_required", False)
        screening.additional_screening_reason = data.get("additional_screening_reason", "")
        screening.prohibited_items_found = data.get("prohibited_items_found", [])
        screening.notes = data.get("notes", [])
        
        # Set related information
        screening.flight_id = data.get("flight_id")
        screening.baggage_ids = data.get("baggage_ids", [])
        screening.security_event_id = data.get("security_event_id")
        
        return screening
    
    def __str__(self) -> str:
        """String representation of the passenger screening.
        
        Returns:
            String representation
        """
        return f"Screening {self.screening_id}: {self.screening_type.value}, Result: {self.result.value}"


class BaggageScreening:
    """Represents a baggage screening event at a security checkpoint."""
    
    def __init__(self,
                 screening_id: Optional[str] = None,
                 baggage_id: str = "",
                 passenger_id: Optional[str] = None,
                 checkpoint_id: str = "",
                 lane_id: Optional[str] = None,
                 timestamp: Optional[datetime] = None):
        """Initialize a baggage screening event.
        
        Args:
            screening_id: Unique identifier for the screening (auto-generated if None)
            baggage_id: ID of the baggage being screened
            passenger_id: ID of the passenger who owns the baggage
            checkpoint_id: ID of the checkpoint where screening occurred
            lane_id: ID of the lane where screening occurred
            timestamp: Time when screening occurred (defaults to now)
        """
        self.screening_id = screening_id or str(uuid.uuid4())
        self.baggage_id = baggage_id
        self.passenger_id = passenger_id
        self.checkpoint_id = checkpoint_id
        self.lane_id = lane_id
        self.timestamp = timestamp or datetime.now()
        
        # Screening details
        self.result: BaggageScreeningResult = BaggageScreeningResult.REQUIRES_MANUAL_INSPECTION
        self.duration: float = 0.0  # Duration in seconds
        self.officer_ids: List[str] = []  # IDs of officers involved
        self.equipment_ids: List[str] = []  # IDs of equipment used
        
        # Additional screening information
        self.manual_inspection_performed: bool = False
        self.manual_inspection_officer_id: Optional[str] = None
        self.prohibited_items_found: List[Dict[str, Any]] = []
        self.notes: List[Dict[str, Any]] = []
        
        # Related information
        self.flight_id: Optional[str] = None
        
        # Security event reference (if an incident occurred)
        self.security_event_id: Optional[str] = None
    
    def complete_screening(self, result: BaggageScreeningResult, duration: float) -> None:
        """Complete the baggage screening with results.
        
        Args:
            result: Result of the screening
            duration: Duration of the screening in seconds
        """
        self.result = result
        self.duration = duration
        
        # Add a note about the completion
        self.add_note(f"Screening completed with result: {result.value}")
    
    def perform_manual_inspection(self, officer_id: str, 
                                  result: BaggageScreeningResult) -> None:
        """Record a manual inspection of the baggage.
        
        Args:
            officer_id: ID of the officer who performed the inspection
            result: Result of the manual inspection
        """
        self.manual_inspection_performed = True
        self.manual_inspection_officer_id = officer_id
        self.result = result
        
        # Add the officer to the list of involved officers
        self.add_officer(officer_id)
        
        # Add a note about the manual inspection
        self.add_note(f"Manual inspection performed by officer {officer_id} with result: {result.value}")
    
    def add_prohibited_item(self, item_type: str, description: str, 
                            action_taken: str) -> None:
        """Add a prohibited item found during screening.
        
        Args:
            item_type: Type of prohibited item
            description: Description of the item
            action_taken: Action taken regarding the item
        """
        self.prohibited_items_found.append({
            "item_type": item_type,
            "description": description,
            "action_taken": action_taken,
            "timestamp": datetime.now().isoformat()
        })
        
        self.add_note(f"Prohibited item found: {item_type} - {description}")
    
    def add_officer(self, officer_id: str) -> None:
        """Add an officer involved in the screening.
        
        Args:
            officer_id: ID of the officer
        """
        if officer_id not in self.officer_ids:
            self.officer_ids.append(officer_id)
    
    def add_equipment(self, equipment_id: str) -> None:
        """Add equipment used in the screening.
        
        Args:
            equipment_id: ID of the equipment
        """
        if equipment_id not in self.equipment_ids:
            self.equipment_ids.append(equipment_id)
    
    def set_passenger(self, passenger_id: str) -> None:
        """Set the passenger associated with the baggage.
        
        Args:
            passenger_id: ID of the passenger
        """
        self.passenger_id = passenger_id
    
    def set_flight(self, flight_id: str) -> None:
        """Set the flight associated with the baggage.
        
        Args:
            flight_id: ID of the flight
        """
        self.flight_id = flight_id
    
    def link_security_event(self, event_id: str) -> None:
        """Link a security event to this screening.
        
        Args:
            event_id: ID of the security event
        """
        self.security_event_id = event_id
        self.add_note(f"Linked to security event: {event_id}")
    
    def add_note(self, note: str) -> None:
        """Add a note to the screening.
        
        Args:
            note: Note text
        """
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "note": note
        })
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the baggage screening to a dictionary representation.
        
        Returns:
            Dictionary representation of the baggage screening
        """
        return {
            "screening_id": self.screening_id,
            "baggage_id": self.baggage_id,
            "passenger_id": self.passenger_id,
            "checkpoint_id": self.checkpoint_id,
            "lane_id": self.lane_id,
            "timestamp": self.timestamp.isoformat(),
            "result": self.result.value,
            "duration": self.duration,
            "officer_ids": self.officer_ids,
            "equipment_ids": self.equipment_ids,
            "manual_inspection_performed": self.manual_inspection_performed,
            "manual_inspection_officer_id": self.manual_inspection_officer_id,
            "prohibited_items_found": self.prohibited_items_found,
            "notes": self.notes,
            "flight_id": self.flight_id,
            "security_event_id": self.security_event_id
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaggageScreening':
        """Create a baggage screening from a dictionary representation.
        
        Args:
            data: Dictionary representation of a baggage screening
            
        Returns:
            BaggageScreening object
        """
        # Create screening with basic properties
        screening = cls(
            screening_id=data.get("screening_id"),
            baggage_id=data.get("baggage_id", ""),
            passenger_id=data.get("passenger_id"),
            checkpoint_id=data.get("checkpoint_id", ""),
            lane_id=data.get("lane_id")
        )
        
        # Set timestamp
        if "timestamp" in data:
            try:
                screening.timestamp = datetime.fromisoformat(data["timestamp"])
            except (ValueError, TypeError):
                screening.timestamp = datetime.now()
        
        # Set screening details
        screening.result = BaggageScreeningResult(data.get("result", BaggageScreeningResult.REQUIRES_MANUAL_INSPECTION.value))
        screening.duration = data.get("duration", 0.0)
        screening.officer_ids = data.get("officer_ids", [])
        screening.equipment_ids = data.get("equipment_ids", [])
        
        # Set additional screening information
        screening.manual_inspection_performed = data.get("manual_inspection_performed", False)
        screening.manual_inspection_officer_id = data.get("manual_inspection_officer_id")
        screening.prohibited_items_found = data.get("prohibited_items_found", [])
        screening.notes = data.get("notes", [])
        
        # Set related information
        screening.flight_id = data.get("flight_id")
        screening.security_event_id = data.get("security_event_id")
        
        return screening
    
    def __str__(self) -> str:
        """String representation of the baggage screening.
        
        Returns:
            String representation
        """
        return f"Baggage Screening {self.screening_id}: Result: {self.result.value}"