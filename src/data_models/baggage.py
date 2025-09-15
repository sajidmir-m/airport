from datetime import datetime
from typing import Dict, Optional, List
from dataclasses import dataclass, field
from enum import Enum


class BaggageState(Enum):
    """Enum representing the possible states of baggage in the system."""
    ACCEPTED = "ACCEPTED"  # Bag accepted at check-in
    SCREENED = "SCREENED"  # Bag passed security screening
    SORTED = "SORTED"      # Bag sorted to correct flight chute
    LOADED = "LOADED"      # Bag loaded onto aircraft
    OFFLOADED = "OFFLOADED"  # Bag removed from aircraft
    DELIVERED = "DELIVERED"  # Bag delivered to claim carousel
    MISHANDLED = "MISHANDLED"  # Bag mishandled or lost
    TRANSFER = "TRANSFER"  # Bag in transfer process


@dataclass
class FlightInfo:
    """Flight information associated with a bag."""
    orig: str  # Origin airport code (IATA)
    dest: str  # Destination airport code (IATA)
    carrier: str  # Airline carrier code
    flight_number: str  # Flight number
    dep_scheduled: datetime  # Scheduled departure time
    dep_estimated: Optional[datetime] = None  # Estimated departure time
    terminal: Optional[str] = None  # Terminal information
    gate: Optional[str] = None  # Gate information


@dataclass
class BaggageEvent:
    """Represents an event that occurred to a bag."""
    type: str  # Event type (e.g., ATR_READ, EDS_EXIT)
    time: datetime  # Time of the event
    device: str  # Device that generated the event
    location: Optional[str] = None  # Location of the event
    extras: Dict = field(default_factory=dict)  # Additional event data


@dataclass
class Baggage:
    """Represents a piece of baggage in the system."""
    bag_id: str  # Unique identifier for the bag
    pnr: str  # Passenger Name Record
    iata_tag: str  # IATA standard bag tag
    flight: FlightInfo  # Flight information
    state: BaggageState  # Current state of the bag
    rfid: Optional[str] = None  # RFID tag ID if available
    weight: Optional[float] = None  # Weight in kg
    dimensions: Optional[Dict[str, float]] = None  # Dimensions in cm
    passenger_id: Optional[str] = None  # Passenger identifier
    priority: bool = False  # Priority handling flag
    last_event: Optional[BaggageEvent] = None  # Last recorded event
    events: List[BaggageEvent] = field(default_factory=list)  # Event history
    eta: Optional[datetime] = None  # Estimated time of arrival at destination
    
    def add_event(self, event: BaggageEvent) -> None:
        """Add a new event to the bag's history and update last_event."""
        self.events.append(event)
        self.last_event = event
        
    def update_state(self, new_state: BaggageState) -> None:
        """Update the bag's state."""
        self.state = new_state
        
    def update_eta(self, new_eta: datetime) -> None:
        """Update the estimated time of arrival."""
        self.eta = new_eta
        
    def is_transfer(self) -> bool:
        """Check if this is a transfer bag."""
        return self.state == BaggageState.TRANSFER
        
    def to_dict(self) -> Dict:
        """Convert the bag object to a dictionary for serialization."""
        return {
            "bag_id": self.bag_id,
            "pnr": self.pnr,
            "iata_tag": self.iata_tag,
            "rfid": self.rfid,
            "flight": {
                "orig": self.flight.orig,
                "dest": self.flight.dest,
                "carrier": self.flight.carrier,
                "flight_number": self.flight.flight_number,
                "dep_scheduled": self.flight.dep_scheduled.isoformat(),
                "dep_estimated": self.flight.dep_estimated.isoformat() if self.flight.dep_estimated else None,
                "terminal": self.flight.terminal,
                "gate": self.flight.gate
            },
            "state": self.state.value,
            "last_event": {
                "type": self.last_event.type,
                "time": self.last_event.time.isoformat(),
                "device": self.last_event.device,
                "location": self.last_event.location,
                "extras": self.last_event.extras
            } if self.last_event else None,
            "weight": self.weight,
            "dimensions": self.dimensions,
            "passenger_id": self.passenger_id,
            "priority": self.priority,
            "eta": self.eta.isoformat() if self.eta else None
        }