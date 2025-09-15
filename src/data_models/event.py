from datetime import datetime
from typing import Dict, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
import uuid


class EventType(Enum):
    """Enum representing the possible types of baggage events."""
    CHECK_IN = "CHECK_IN"  # Bag checked in at counter/kiosk
    ATR_READ = "ATR_READ"  # Automatic Tag Reader scan
    ATR_FAIL = "ATR_FAIL"  # ATR failed to read tag
    MANUAL_ENCODE = "MANUAL_ENCODE"  # Manual encoding of bag
    EDS_ENTRY = "EDS_ENTRY"  # Bag entered Explosive Detection System
    EDS_EXIT = "EDS_EXIT"  # Bag exited EDS (cleared)
    EDS_ALARM = "EDS_ALARM"  # EDS alarm triggered
    SECONDARY_SCREENING = "SECONDARY_SCREENING"  # Secondary security screening
    SORTATION = "SORTATION"  # Bag sorted to chute/make-up area
    MAKE_UP = "MAKE_UP"  # Bag arrived at make-up area
    LOADING = "LOADING"  # Bag loaded onto aircraft
    OFFLOADING = "OFFLOADING"  # Bag offloaded from aircraft
    TRANSFER_IN = "TRANSFER_IN"  # Transfer bag received
    TRANSFER_OUT = "TRANSFER_OUT"  # Transfer bag sent
    CLAIM_ENTRY = "CLAIM_ENTRY"  # Bag entered claim area
    CLAIM_EXIT = "CLAIM_EXIT"  # Bag exited claim area (picked up)
    MISHANDLED = "MISHANDLED"  # Bag mishandled or lost
    RECIRCULATION = "RECIRCULATION"  # Bag sent to recirculation loop
    JAM = "JAM"  # Bag involved in a jam
    SYSTEM_ERROR = "SYSTEM_ERROR"  # System error related to bag


@dataclass
class Event:
    """Represents an event in the baggage handling system."""
    event_id: str = field(default_factory=lambda: f"evt-{uuid.uuid4().hex[:5]}")  # Unique event ID
    bag_id: str  # ID of the bag associated with this event
    type: EventType  # Type of event
    time: datetime = field(default_factory=datetime.now)  # Time of the event
    location: str  # Location where the event occurred
    device_id: str  # ID of the device that generated the event
    read_ok: bool = True  # Whether the read was successful (for ATR events)
    extras: Dict[str, Any] = field(default_factory=dict)  # Additional event data
    flight_id: Optional[str] = None  # Associated flight ID if applicable
    operator_id: Optional[str] = None  # ID of operator if manually processed
    duration_ms: Optional[int] = None  # Duration of the event in milliseconds
    next_location: Optional[str] = None  # Next expected location
    
    def to_dict(self) -> Dict:
        """Convert the event object to a dictionary for serialization."""
        return {
            "event_id": self.event_id,
            "bag_id": self.bag_id,
            "type": self.type.value,
            "time": self.time.isoformat(),
            "location": self.location,
            "device_id": self.device_id,
            "read_ok": self.read_ok,
            "extras": self.extras,
            "flight_id": self.flight_id,
            "operator_id": self.operator_id,
            "duration_ms": self.duration_ms,
            "next_location": self.next_location
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Event':
        """Create an Event object from a dictionary."""
        # Convert string event type to enum
        event_type = EventType(data["type"])
        
        # Parse ISO format datetime
        event_time = datetime.fromisoformat(data["time"])
        
        return cls(
            event_id=data.get("event_id"),
            bag_id=data["bag_id"],
            type=event_type,
            time=event_time,
            location=data["location"],
            device_id=data["device_id"],
            read_ok=data.get("read_ok", True),
            extras=data.get("extras", {}),
            flight_id=data.get("flight_id"),
            operator_id=data.get("operator_id"),
            duration_ms=data.get("duration_ms"),
            next_location=data.get("next_location")
        )