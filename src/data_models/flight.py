from datetime import datetime
from typing import Dict, Optional, List
from dataclasses import dataclass, field
from enum import Enum


class FlightStatus(Enum):
    """Enum representing the possible statuses of a flight."""
    SCHEDULED = "SCHEDULED"  # Flight is scheduled
    BOARDING = "BOARDING"  # Flight is boarding
    DEPARTED = "DEPARTED"  # Flight has departed
    ARRIVED = "ARRIVED"  # Flight has arrived
    DELAYED = "DELAYED"  # Flight is delayed
    CANCELLED = "CANCELLED"  # Flight is cancelled
    DIVERTED = "DIVERTED"  # Flight is diverted


@dataclass
class Flight:
    """Represents a flight in the system."""
    flight_id: str  # Unique identifier for the flight
    carrier: str  # Airline carrier code
    flight_number: str  # Flight number
    orig: str  # Origin airport code (IATA)
    dest: str  # Destination airport code (IATA)
    dep_scheduled: datetime  # Scheduled departure time
    arr_scheduled: datetime  # Scheduled arrival time
    status: FlightStatus  # Current status of the flight
    aircraft_type: Optional[str] = None  # Aircraft type
    aircraft_registration: Optional[str] = None  # Aircraft registration
    dep_terminal: Optional[str] = None  # Departure terminal
    dep_gate: Optional[str] = None  # Departure gate
    arr_terminal: Optional[str] = None  # Arrival terminal
    arr_gate: Optional[str] = None  # Arrival gate
    dep_actual: Optional[datetime] = None  # Actual departure time
    arr_actual: Optional[datetime] = None  # Actual arrival time
    dep_estimated: Optional[datetime] = None  # Estimated departure time
    arr_estimated: Optional[datetime] = None  # Estimated arrival time
    baggage_claim: Optional[str] = None  # Baggage claim information
    make_up_area: Optional[str] = None  # Make-up area for baggage
    baggage_count: int = 0  # Number of bags for this flight
    baggage_loaded: int = 0  # Number of bags loaded onto aircraft
    baggage_offloaded: int = 0  # Number of bags offloaded from aircraft
    baggage_transfer: int = 0  # Number of transfer bags
    
    def update_status(self, new_status: FlightStatus) -> None:
        """Update the flight status."""
        self.status = new_status
        
    def update_departure(self, actual_time: datetime) -> None:
        """Update the actual departure time and set status to DEPARTED."""
        self.dep_actual = actual_time
        self.status = FlightStatus.DEPARTED
        
    def update_arrival(self, actual_time: datetime) -> None:
        """Update the actual arrival time and set status to ARRIVED."""
        self.arr_actual = actual_time
        self.status = FlightStatus.ARRIVED
        
    def is_delayed(self) -> bool:
        """Check if the flight is delayed."""
        return self.status == FlightStatus.DELAYED
        
    def increment_baggage_count(self) -> None:
        """Increment the baggage count for this flight."""
        self.baggage_count += 1
        
    def increment_baggage_loaded(self) -> None:
        """Increment the count of bags loaded onto the aircraft."""
        self.baggage_loaded += 1
        
    def increment_baggage_offloaded(self) -> None:
        """Increment the count of bags offloaded from the aircraft."""
        self.baggage_offloaded += 1
        
    def increment_baggage_transfer(self) -> None:
        """Increment the count of transfer bags."""
        self.baggage_transfer += 1
        
    def to_dict(self) -> Dict:
        """Convert the flight object to a dictionary for serialization."""
        return {
            "flight_id": self.flight_id,
            "carrier": self.carrier,
            "flight_number": self.flight_number,
            "orig": self.orig,
            "dest": self.dest,
            "dep_scheduled": self.dep_scheduled.isoformat(),
            "arr_scheduled": self.arr_scheduled.isoformat(),
            "status": self.status.value,
            "aircraft_type": self.aircraft_type,
            "aircraft_registration": self.aircraft_registration,
            "dep_terminal": self.dep_terminal,
            "dep_gate": self.dep_gate,
            "arr_terminal": self.arr_terminal,
            "arr_gate": self.arr_gate,
            "dep_actual": self.dep_actual.isoformat() if self.dep_actual else None,
            "arr_actual": self.arr_actual.isoformat() if self.arr_actual else None,
            "dep_estimated": self.dep_estimated.isoformat() if self.dep_estimated else None,
            "arr_estimated": self.arr_estimated.isoformat() if self.arr_estimated else None,
            "baggage_claim": self.baggage_claim,
            "make_up_area": self.make_up_area,
            "baggage_count": self.baggage_count,
            "baggage_loaded": self.baggage_loaded,
            "baggage_offloaded": self.baggage_offloaded,
            "baggage_transfer": self.baggage_transfer
        }