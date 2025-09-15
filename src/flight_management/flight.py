from enum import Enum, auto
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Set
import uuid


class FlightStatus(Enum):
    """Enum representing different statuses of a flight."""
    SCHEDULED = auto()      # Flight is scheduled but not yet active
    CHECK_IN_OPEN = auto()  # Check-in is open for the flight
    BOARDING = auto()       # Flight is boarding
    DEPARTED = auto()       # Flight has departed
    ARRIVED = auto()        # Flight has arrived at destination
    DELAYED = auto()        # Flight is delayed
    CANCELLED = auto()      # Flight is cancelled
    DIVERTED = auto()       # Flight is diverted to another airport
    IN_AIR = auto()         # Flight is currently in the air
    FINAL_APPROACH = auto() # Flight is on final approach to destination
    LANDED = auto()         # Flight has landed but not yet at gate
    AT_GATE = auto()        # Flight is at the gate


class Flight:
    """Class representing a flight in the airport system."""
    
    def __init__(self, 
                 flight_number: str,
                 airline_code: str,
                 origin: str,
                 destination: str,
                 scheduled_departure: datetime,
                 scheduled_arrival: datetime,
                 aircraft_id: Optional[str] = None,
                 gate: Optional[str] = None,
                 status: FlightStatus = FlightStatus.SCHEDULED,
                 flight_id: Optional[str] = None):
        """Initialize a new flight.
        
        Args:
            flight_number: The flight number (e.g., "123")
            airline_code: The airline code (e.g., "AA" for American Airlines)
            origin: The origin airport code
            destination: The destination airport code
            scheduled_departure: The scheduled departure time
            scheduled_arrival: The scheduled arrival time
            aircraft_id: The ID of the aircraft assigned to this flight
            gate: The gate assigned to this flight
            status: The current status of the flight
            flight_id: Unique identifier for the flight (generated if not provided)
        """
        self.flight_id = flight_id or str(uuid.uuid4())
        self.flight_number = flight_number
        self.airline_code = airline_code
        self.full_flight_number = f"{airline_code}{flight_number}"
        self.origin = origin
        self.destination = destination
        self.scheduled_departure = scheduled_departure
        self.scheduled_arrival = scheduled_arrival
        self.actual_departure = None
        self.actual_arrival = None
        self.estimated_departure = scheduled_departure
        self.estimated_arrival = scheduled_arrival
        self.aircraft_id = aircraft_id
        self.gate = gate
        self.status = status
        self.passengers: Set[str] = set()  # Set of passenger IDs
        self.crew: Set[str] = set()  # Set of crew member IDs
        self.baggage_count = 0
        self.cargo_weight = 0.0
        self.delay_reason = None
        self.last_updated = datetime.now()
        self.remarks = ""
    
    def update_status(self, new_status: FlightStatus, remarks: Optional[str] = None) -> None:
        """Update the status of the flight.
        
        Args:
            new_status: The new status of the flight
            remarks: Optional remarks about the status change
        """
        self.status = new_status
        if remarks:
            self.remarks = remarks
        self.last_updated = datetime.now()
        
        # Update actual times based on status
        if new_status == FlightStatus.DEPARTED:
            self.actual_departure = datetime.now()
        elif new_status == FlightStatus.ARRIVED:
            self.actual_arrival = datetime.now()
    
    def delay(self, new_departure: datetime, reason: str) -> None:
        """Mark the flight as delayed.
        
        Args:
            new_departure: The new estimated departure time
            reason: The reason for the delay
        """
        self.status = FlightStatus.DELAYED
        self.estimated_departure = new_departure
        
        # Adjust estimated arrival based on original flight duration
        if self.scheduled_departure and self.scheduled_arrival:
            original_duration = self.scheduled_arrival - self.scheduled_departure
            self.estimated_arrival = new_departure + original_duration
        
        self.delay_reason = reason
        self.remarks = f"Delayed: {reason}"
        self.last_updated = datetime.now()
    
    def cancel(self, reason: str) -> None:
        """Cancel the flight.
        
        Args:
            reason: The reason for cancellation
        """
        self.status = FlightStatus.CANCELLED
        self.remarks = f"Cancelled: {reason}"
        self.last_updated = datetime.now()
    
    def divert(self, new_destination: str, reason: str) -> None:
        """Divert the flight to a new destination.
        
        Args:
            new_destination: The new destination airport code
            reason: The reason for the diversion
        """
        self.status = FlightStatus.DIVERTED
        self.destination = new_destination
        self.remarks = f"Diverted to {new_destination}: {reason}"
        self.last_updated = datetime.now()
    
    def assign_gate(self, gate: str) -> None:
        """Assign a gate to the flight.
        
        Args:
            gate: The gate to assign
        """
        self.gate = gate
        self.last_updated = datetime.now()
    
    def assign_aircraft(self, aircraft_id: str) -> None:
        """Assign an aircraft to the flight.
        
        Args:
            aircraft_id: The ID of the aircraft to assign
        """
        self.aircraft_id = aircraft_id
        self.last_updated = datetime.now()
    
    def add_passenger(self, passenger_id: str) -> None:
        """Add a passenger to the flight.
        
        Args:
            passenger_id: The ID of the passenger to add
        """
        self.passengers.add(passenger_id)
        self.last_updated = datetime.now()
    
    def remove_passenger(self, passenger_id: str) -> bool:
        """Remove a passenger from the flight.
        
        Args:
            passenger_id: The ID of the passenger to remove
            
        Returns:
            True if the passenger was removed, False if not found
        """
        if passenger_id in self.passengers:
            self.passengers.remove(passenger_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_crew_member(self, crew_id: str) -> None:
        """Add a crew member to the flight.
        
        Args:
            crew_id: The ID of the crew member to add
        """
        self.crew.add(crew_id)
        self.last_updated = datetime.now()
    
    def remove_crew_member(self, crew_id: str) -> bool:
        """Remove a crew member from the flight.
        
        Args:
            crew_id: The ID of the crew member to remove
            
        Returns:
            True if the crew member was removed, False if not found
        """
        if crew_id in self.crew:
            self.crew.remove(crew_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def update_baggage_count(self, count: int) -> None:
        """Update the baggage count for the flight.
        
        Args:
            count: The new baggage count
        """
        self.baggage_count = count
        self.last_updated = datetime.now()
    
    def update_cargo_weight(self, weight: float) -> None:
        """Update the cargo weight for the flight.
        
        Args:
            weight: The new cargo weight in kg
        """
        self.cargo_weight = weight
        self.last_updated = datetime.now()
    
    def is_international(self) -> bool:
        """Check if the flight is international.
        
        Returns:
            True if the flight is international, False otherwise
        """
        # This is a simplified check. In a real system, you would have a database of
        # airport countries to make this determination.
        return self.origin[:2] != self.destination[:2]
    
    def get_flight_duration(self) -> timedelta:
        """Get the scheduled duration of the flight.
        
        Returns:
            The scheduled duration as a timedelta
        """
        return self.scheduled_arrival - self.scheduled_departure
    
    def get_actual_duration(self) -> Optional[timedelta]:
        """Get the actual duration of the flight if available.
        
        Returns:
            The actual duration as a timedelta, or None if not available
        """
        if self.actual_departure and self.actual_arrival:
            return self.actual_arrival - self.actual_departure
        return None
    
    def get_delay_duration(self) -> Optional[timedelta]:
        """Get the delay duration if the flight is delayed.
        
        Returns:
            The delay duration as a timedelta, or None if not delayed
        """
        if self.status == FlightStatus.DELAYED:
            return self.estimated_departure - self.scheduled_departure
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the flight to a dictionary representation.
        
        Returns:
            Dictionary representation of the flight
        """
        return {
            "flight_id": self.flight_id,
            "flight_number": self.flight_number,
            "airline_code": self.airline_code,
            "full_flight_number": self.full_flight_number,
            "origin": self.origin,
            "destination": self.destination,
            "scheduled_departure": self.scheduled_departure.isoformat(),
            "scheduled_arrival": self.scheduled_arrival.isoformat(),
            "actual_departure": self.actual_departure.isoformat() if self.actual_departure else None,
            "actual_arrival": self.actual_arrival.isoformat() if self.actual_arrival else None,
            "estimated_departure": self.estimated_departure.isoformat(),
            "estimated_arrival": self.estimated_arrival.isoformat(),
            "aircraft_id": self.aircraft_id,
            "gate": self.gate,
            "status": self.status.name,
            "passengers": list(self.passengers),
            "crew": list(self.crew),
            "baggage_count": self.baggage_count,
            "cargo_weight": self.cargo_weight,
            "delay_reason": self.delay_reason,
            "last_updated": self.last_updated.isoformat(),
            "remarks": self.remarks
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Flight':
        """Create a Flight instance from a dictionary.
        
        Args:
            data: Dictionary containing flight data
            
        Returns:
            A new Flight instance
        """
        flight = cls(
            flight_number=data["flight_number"],
            airline_code=data["airline_code"],
            origin=data["origin"],
            destination=data["destination"],
            scheduled_departure=datetime.fromisoformat(data["scheduled_departure"]),
            scheduled_arrival=datetime.fromisoformat(data["scheduled_arrival"]),
            aircraft_id=data.get("aircraft_id"),
            gate=data.get("gate"),
            status=FlightStatus[data["status"]],
            flight_id=data["flight_id"]
        )
        
        if data.get("actual_departure"):
            flight.actual_departure = datetime.fromisoformat(data["actual_departure"])
        
        if data.get("actual_arrival"):
            flight.actual_arrival = datetime.fromisoformat(data["actual_arrival"])
        
        flight.estimated_departure = datetime.fromisoformat(data["estimated_departure"])
        flight.estimated_arrival = datetime.fromisoformat(data["estimated_arrival"])
        flight.passengers = set(data.get("passengers", []))
        flight.crew = set(data.get("crew", []))
        flight.baggage_count = data.get("baggage_count", 0)
        flight.cargo_weight = data.get("cargo_weight", 0.0)
        flight.delay_reason = data.get("delay_reason")
        flight.last_updated = datetime.fromisoformat(data["last_updated"])
        flight.remarks = data.get("remarks", "")
        
        return flight
    
    def __str__(self) -> str:
        """Return a string representation of the flight.
        
        Returns:
            String representation of the flight
        """
        return f"Flight {self.full_flight_number} from {self.origin} to {self.destination}, " \
               f"Status: {self.status.name}, Departure: {self.scheduled_departure.isoformat()}"