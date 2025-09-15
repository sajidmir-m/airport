from enum import Enum, auto
from typing import Dict, Any, Optional, List
import uuid
from datetime import datetime, timedelta


class AircraftType(Enum):
    """Enum representing different types of aircraft."""
    NARROW_BODY = auto()  # Single-aisle aircraft (e.g., Boeing 737, Airbus A320)
    WIDE_BODY = auto()    # Twin-aisle aircraft (e.g., Boeing 777, Airbus A350)
    REGIONAL = auto()     # Regional jets and turboprops (e.g., Embraer E-Jets, Bombardier CRJ)
    CARGO = auto()        # Dedicated cargo aircraft
    PRIVATE = auto()      # Private/business jets


class Aircraft:
    """Class representing an aircraft in the airport system."""
    
    def __init__(self, 
                 registration: str,
                 model: str,
                 airline_code: str,
                 aircraft_type: AircraftType,
                 capacity: int,
                 manufacturing_date: Optional[datetime] = None,
                 last_maintenance: Optional[datetime] = None,
                 aircraft_id: Optional[str] = None):
        """Initialize a new aircraft.
        
        Args:
            registration: The aircraft registration number (e.g., "N12345")
            model: The aircraft model (e.g., "Boeing 737-800")
            airline_code: The airline code that owns this aircraft
            aircraft_type: The type of aircraft
            capacity: The passenger capacity
            manufacturing_date: The date the aircraft was manufactured
            last_maintenance: The date of the last maintenance check
            aircraft_id: Unique identifier for the aircraft (generated if not provided)
        """
        self.aircraft_id = aircraft_id or str(uuid.uuid4())
        self.registration = registration
        self.model = model
        self.airline_code = airline_code
        self.aircraft_type = aircraft_type
        self.capacity = capacity
        self.manufacturing_date = manufacturing_date
        self.last_maintenance = last_maintenance
        self.total_flight_hours = 0.0
        self.total_flight_cycles = 0
        self.status = "AVAILABLE"  # AVAILABLE, IN_FLIGHT, MAINTENANCE, OUT_OF_SERVICE
        self.current_location = None  # Airport code where the aircraft is currently located
        self.assigned_flight = None  # Current flight ID if assigned
        self.cargo_capacity = 0.0  # Cargo capacity in kg
        self.fuel_capacity = 0.0  # Fuel capacity in liters
        self.current_fuel = 0.0  # Current fuel level in liters
        self.equipment = {}  # Dictionary of special equipment on board
        self.notes = ""
        self.last_updated = datetime.now()
    
    def assign_to_flight(self, flight_id: str) -> None:
        """Assign the aircraft to a flight.
        
        Args:
            flight_id: The ID of the flight to assign
        """
        self.assigned_flight = flight_id
        self.status = "ASSIGNED"
        self.last_updated = datetime.now()
    
    def unassign_from_flight(self) -> None:
        """Unassign the aircraft from its current flight."""
        self.assigned_flight = None
        self.status = "AVAILABLE"
        self.last_updated = datetime.now()
    
    def update_location(self, airport_code: str) -> None:
        """Update the current location of the aircraft.
        
        Args:
            airport_code: The airport code where the aircraft is now located
        """
        self.current_location = airport_code
        self.last_updated = datetime.now()
    
    def set_status(self, status: str) -> None:
        """Set the status of the aircraft.
        
        Args:
            status: The new status (AVAILABLE, IN_FLIGHT, MAINTENANCE, OUT_OF_SERVICE)
        """
        valid_statuses = ["AVAILABLE", "IN_FLIGHT", "MAINTENANCE", "OUT_OF_SERVICE", "ASSIGNED"]
        if status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of {valid_statuses}")
        
        self.status = status
        self.last_updated = datetime.now()
    
    def record_flight(self, hours: float, cycles: int = 1) -> None:
        """Record flight hours and cycles for the aircraft.
        
        Args:
            hours: The number of flight hours to add
            cycles: The number of flight cycles to add (default: 1)
        """
        self.total_flight_hours += hours
        self.total_flight_cycles += cycles
        self.last_updated = datetime.now()
    
    def perform_maintenance(self, notes: str = "") -> None:
        """Record that maintenance has been performed on the aircraft.
        
        Args:
            notes: Notes about the maintenance performed
        """
        self.last_maintenance = datetime.now()
        if notes:
            self.notes = f"{datetime.now().isoformat()}: Maintenance - {notes}\n{self.notes}"
        self.status = "AVAILABLE"
        self.last_updated = datetime.now()
    
    def schedule_maintenance(self) -> None:
        """Schedule the aircraft for maintenance."""
        self.status = "MAINTENANCE"
        self.last_updated = datetime.now()
    
    def refuel(self, amount: float) -> None:
        """Refuel the aircraft.
        
        Args:
            amount: The amount of fuel to add in liters
        """
        if self.current_fuel + amount > self.fuel_capacity:
            self.current_fuel = self.fuel_capacity
        else:
            self.current_fuel += amount
        self.last_updated = datetime.now()
    
    def set_fuel_level(self, level: float) -> None:
        """Set the current fuel level.
        
        Args:
            level: The fuel level to set in liters
        """
        if level > self.fuel_capacity:
            raise ValueError(f"Fuel level exceeds capacity of {self.fuel_capacity} liters")
        self.current_fuel = level
        self.last_updated = datetime.now()
    
    def add_equipment(self, equipment_name: str, details: Any) -> None:
        """Add special equipment to the aircraft.
        
        Args:
            equipment_name: The name of the equipment
            details: Details about the equipment
        """
        self.equipment[equipment_name] = details
        self.last_updated = datetime.now()
    
    def remove_equipment(self, equipment_name: str) -> bool:
        """Remove special equipment from the aircraft.
        
        Args:
            equipment_name: The name of the equipment to remove
            
        Returns:
            True if the equipment was removed, False if not found
        """
        if equipment_name in self.equipment:
            del self.equipment[equipment_name]
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_note(self, note: str) -> None:
        """Add a note to the aircraft's record.
        
        Args:
            note: The note to add
        """
        self.notes = f"{datetime.now().isoformat()}: {note}\n{self.notes}"
        self.last_updated = datetime.now()
    
    def needs_maintenance(self, hours_threshold: float = 500.0, days_threshold: int = 90) -> bool:
        """Check if the aircraft needs maintenance based on flight hours or time since last maintenance.
        
        Args:
            hours_threshold: The number of flight hours after which maintenance is needed
            days_threshold: The number of days after which maintenance is needed
            
        Returns:
            True if maintenance is needed, False otherwise
        """
        if not self.last_maintenance:
            return True
        
        hours_since_maintenance = self.total_flight_hours - getattr(self, "_last_maintenance_hours", 0)
        days_since_maintenance = (datetime.now() - self.last_maintenance).days
        
        return hours_since_maintenance >= hours_threshold or days_since_maintenance >= days_threshold
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the aircraft to a dictionary representation.
        
        Returns:
            Dictionary representation of the aircraft
        """
        return {
            "aircraft_id": self.aircraft_id,
            "registration": self.registration,
            "model": self.model,
            "airline_code": self.airline_code,
            "aircraft_type": self.aircraft_type.name,
            "capacity": self.capacity,
            "manufacturing_date": self.manufacturing_date.isoformat() if self.manufacturing_date else None,
            "last_maintenance": self.last_maintenance.isoformat() if self.last_maintenance else None,
            "total_flight_hours": self.total_flight_hours,
            "total_flight_cycles": self.total_flight_cycles,
            "status": self.status,
            "current_location": self.current_location,
            "assigned_flight": self.assigned_flight,
            "cargo_capacity": self.cargo_capacity,
            "fuel_capacity": self.fuel_capacity,
            "current_fuel": self.current_fuel,
            "equipment": self.equipment,
            "notes": self.notes,
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Aircraft':
        """Create an Aircraft instance from a dictionary.
        
        Args:
            data: Dictionary containing aircraft data
            
        Returns:
            A new Aircraft instance
        """
        aircraft = cls(
            registration=data["registration"],
            model=data["model"],
            airline_code=data["airline_code"],
            aircraft_type=AircraftType[data["aircraft_type"]],
            capacity=data["capacity"],
            manufacturing_date=datetime.fromisoformat(data["manufacturing_date"]) if data.get("manufacturing_date") else None,
            last_maintenance=datetime.fromisoformat(data["last_maintenance"]) if data.get("last_maintenance") else None,
            aircraft_id=data["aircraft_id"]
        )
        
        aircraft.total_flight_hours = data.get("total_flight_hours", 0.0)
        aircraft.total_flight_cycles = data.get("total_flight_cycles", 0)
        aircraft.status = data.get("status", "AVAILABLE")
        aircraft.current_location = data.get("current_location")
        aircraft.assigned_flight = data.get("assigned_flight")
        aircraft.cargo_capacity = data.get("cargo_capacity", 0.0)
        aircraft.fuel_capacity = data.get("fuel_capacity", 0.0)
        aircraft.current_fuel = data.get("current_fuel", 0.0)
        aircraft.equipment = data.get("equipment", {})
        aircraft.notes = data.get("notes", "")
        aircraft.last_updated = datetime.fromisoformat(data["last_updated"])
        
        return aircraft
    
    def __str__(self) -> str:
        """Return a string representation of the aircraft.
        
        Returns:
            String representation of the aircraft
        """
        return f"{self.registration} - {self.model} ({self.airline_code}), Status: {self.status}"