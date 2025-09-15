from enum import Enum, auto
from datetime import datetime
from typing import Dict, Any, Optional
import uuid


class BaggageEventType(Enum):
    """Enum representing different types of baggage events."""
    CHECK_IN = auto()           # Baggage checked in at counter or kiosk
    SECURITY_SCREENING = auto() # Baggage passed through security screening
    SORTING = auto()            # Baggage sorted in the sorting system
    LOADING = auto()            # Baggage loaded onto aircraft
    UNLOADING = auto()          # Baggage unloaded from aircraft
    TRANSFER = auto()           # Baggage transferred between flights
    CAROUSEL = auto()           # Baggage placed on carousel for pickup
    PICKUP = auto()             # Baggage picked up by passenger
    MISSING = auto()            # Baggage reported missing
    FOUND = auto()              # Missing baggage found
    DAMAGED = auto()            # Baggage reported damaged
    DELAYED = auto()            # Baggage delayed in transit
    CUSTOMS = auto()            # Baggage in customs inspection
    STORAGE = auto()            # Baggage placed in storage
    DELIVERY = auto()           # Baggage out for delivery (for delayed/missing bags)


class BaggageEvent:
    """Class representing a baggage event in the tracking system."""
    
    def __init__(self, 
                 bag_tag_id: str, 
                 event_type: BaggageEventType, 
                 location: str, 
                 timestamp: Optional[datetime] = None,
                 details: Optional[Dict[str, Any]] = None):
        """Initialize a new baggage event.
        
        Args:
            bag_tag_id: The unique identifier for the baggage tag
            event_type: The type of event that occurred
            location: The location where the event occurred
            timestamp: The time when the event occurred (defaults to current time)
            details: Additional details about the event
        """
        self.event_id = str(uuid.uuid4())
        self.bag_tag_id = bag_tag_id
        self.event_type = event_type
        self.location = location
        self.timestamp = timestamp or datetime.now()
        self.details = details or {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the event to a dictionary representation.
        
        Returns:
            Dictionary representation of the event
        """
        return {
            "event_id": self.event_id,
            "bag_tag_id": self.bag_tag_id,
            "event_type": self.event_type.name,
            "location": self.location,
            "timestamp": self.timestamp.isoformat(),
            "details": self.details
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaggageEvent':
        """Create a BaggageEvent instance from a dictionary.
        
        Args:
            data: Dictionary containing event data
            
        Returns:
            A new BaggageEvent instance
        """
        event = cls(
            bag_tag_id=data["bag_tag_id"],
            event_type=BaggageEventType[data["event_type"]],
            location=data["location"],
            timestamp=datetime.fromisoformat(data["timestamp"]),
            details=data.get("details", {})
        )
        event.event_id = data["event_id"]
        return event
    
    def __str__(self) -> str:
        """Return a string representation of the event.
        
        Returns:
            String representation of the event
        """
        return f"BaggageEvent(id={self.event_id}, tag={self.bag_tag_id}, type={self.event_type.name}, " \
               f"location={self.location}, time={self.timestamp.isoformat()})"