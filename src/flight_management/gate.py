from enum import Enum, auto
from typing import Dict, Any, Optional, List
import uuid
from datetime import datetime, timedelta


class GateStatus(Enum):
    """Enum representing different statuses of an airport gate."""
    AVAILABLE = auto()    # Gate is available for assignment
    OCCUPIED = auto()     # Gate is currently occupied by an aircraft
    RESERVED = auto()     # Gate is reserved for an upcoming flight
    CLOSED = auto()       # Gate is closed for use
    MAINTENANCE = auto()  # Gate is under maintenance


class Gate:
    """Class representing an airport gate in the flight management system."""
    
    def __init__(self, 
                 gate_number: str,
                 terminal: str,
                 status: GateStatus = GateStatus.AVAILABLE,
                 aircraft_type_compatibility: Optional[List[str]] = None,
                 gate_id: Optional[str] = None):
        """Initialize a new gate.
        
        Args:
            gate_number: The gate number or identifier
            terminal: The terminal where the gate is located
            status: The current status of the gate
            aircraft_type_compatibility: List of aircraft types compatible with this gate
            gate_id: Unique identifier for the gate (generated if not provided)
        """
        self.gate_id = gate_id or str(uuid.uuid4())
        self.gate_number = gate_number
        self.terminal = terminal
        self.status = status
        self.aircraft_type_compatibility = aircraft_type_compatibility or []
        self.current_aircraft_id = None  # ID of the aircraft currently at the gate
        self.assigned_flight_id = None   # ID of the flight assigned to this gate
        self.reservation_start = None     # Start time of the current reservation
        self.reservation_end = None       # End time of the current reservation
        self.last_cleaned = datetime.now()
        self.has_jetway = True            # Whether the gate has a jetway/boarding bridge
        self.has_power_supply = True      # Whether the gate has ground power supply
        self.has_preconditioned_air = True  # Whether the gate has preconditioned air
        self.max_wingspan = 0.0           # Maximum wingspan in meters
        self.max_length = 0.0             # Maximum aircraft length in meters
        self.notes = ""
        self.last_updated = datetime.now()
    
    def assign_flight(self, flight_id: str, start_time: datetime, end_time: datetime) -> None:
        """Assign a flight to this gate.
        
        Args:
            flight_id: The ID of the flight to assign
            start_time: The start time of the reservation
            end_time: The end time of the reservation
        """
        self.assigned_flight_id = flight_id
        self.reservation_start = start_time
        self.reservation_end = end_time
        self.status = GateStatus.RESERVED
        self.last_updated = datetime.now()
    
    def unassign_flight(self) -> None:
        """Unassign the current flight from this gate."""
        self.assigned_flight_id = None
        self.reservation_start = None
        self.reservation_end = None
        self.status = GateStatus.AVAILABLE
        self.last_updated = datetime.now()
    
    def occupy(self, aircraft_id: str) -> None:
        """Mark the gate as occupied by an aircraft.
        
        Args:
            aircraft_id: The ID of the aircraft occupying the gate
        """
        self.current_aircraft_id = aircraft_id
        self.status = GateStatus.OCCUPIED
        self.last_updated = datetime.now()
    
    def vacate(self) -> None:
        """Mark the gate as vacated by the current aircraft."""
        self.current_aircraft_id = None
        if self.assigned_flight_id:
            self.status = GateStatus.RESERVED
        else:
            self.status = GateStatus.AVAILABLE
        self.last_updated = datetime.now()
    
    def close_gate(self, reason: str = "") -> None:
        """Close the gate for use.
        
        Args:
            reason: The reason for closing the gate
        """
        self.status = GateStatus.CLOSED
        if reason:
            self.add_note(f"Gate closed: {reason}")
        self.last_updated = datetime.now()
    
    def open_gate(self) -> None:
        """Open the gate for use."""
        self.status = GateStatus.AVAILABLE
        self.last_updated = datetime.now()
    
    def set_maintenance(self, reason: str = "") -> None:
        """Set the gate to maintenance status.
        
        Args:
            reason: The reason for maintenance
        """
        self.status = GateStatus.MAINTENANCE
        if reason:
            self.add_note(f"Maintenance: {reason}")
        self.last_updated = datetime.now()
    
    def complete_maintenance(self) -> None:
        """Complete maintenance on the gate."""
        self.status = GateStatus.AVAILABLE
        self.add_note("Maintenance completed")
        self.last_updated = datetime.now()
    
    def record_cleaning(self) -> None:
        """Record that the gate has been cleaned."""
        self.last_cleaned = datetime.now()
        self.add_note("Gate cleaned")
        self.last_updated = datetime.now()
    
    def add_aircraft_compatibility(self, aircraft_type: str) -> None:
        """Add an aircraft type to the compatibility list.
        
        Args:
            aircraft_type: The aircraft type to add
        """
        if aircraft_type not in self.aircraft_type_compatibility:
            self.aircraft_type_compatibility.append(aircraft_type)
            self.last_updated = datetime.now()
    
    def remove_aircraft_compatibility(self, aircraft_type: str) -> bool:
        """Remove an aircraft type from the compatibility list.
        
        Args:
            aircraft_type: The aircraft type to remove
            
        Returns:
            True if the aircraft type was removed, False if not found
        """
        if aircraft_type in self.aircraft_type_compatibility:
            self.aircraft_type_compatibility.remove(aircraft_type)
            self.last_updated = datetime.now()
            return True
        return False
    
    def is_compatible_with_aircraft(self, aircraft_type: str) -> bool:
        """Check if the gate is compatible with a specific aircraft type.
        
        Args:
            aircraft_type: The aircraft type to check
            
        Returns:
            True if the gate is compatible, False otherwise
        """
        return aircraft_type in self.aircraft_type_compatibility
    
    def is_available_during(self, start_time: datetime, end_time: datetime) -> bool:
        """Check if the gate is available during a specific time period.
        
        Args:
            start_time: The start time to check
            end_time: The end time to check
            
        Returns:
            True if the gate is available during the entire period, False otherwise
        """
        if self.status in [GateStatus.CLOSED, GateStatus.MAINTENANCE]:
            return False
        
        if not self.reservation_start or not self.reservation_end:
            return self.status == GateStatus.AVAILABLE
        
        # Check if the requested time period overlaps with the current reservation
        return not (start_time < self.reservation_end and end_time > self.reservation_start)
    
    def add_note(self, note: str) -> None:
        """Add a note to the gate's record.
        
        Args:
            note: The note to add
        """
        self.notes = f"{datetime.now().isoformat()}: {note}\n{self.notes}"
        self.last_updated = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the gate to a dictionary representation.
        
        Returns:
            Dictionary representation of the gate
        """
        return {
            "gate_id": self.gate_id,
            "gate_number": self.gate_number,
            "terminal": self.terminal,
            "status": self.status.name,
            "aircraft_type_compatibility": self.aircraft_type_compatibility,
            "current_aircraft_id": self.current_aircraft_id,
            "assigned_flight_id": self.assigned_flight_id,
            "reservation_start": self.reservation_start.isoformat() if self.reservation_start else None,
            "reservation_end": self.reservation_end.isoformat() if self.reservation_end else None,
            "last_cleaned": self.last_cleaned.isoformat(),
            "has_jetway": self.has_jetway,
            "has_power_supply": self.has_power_supply,
            "has_preconditioned_air": self.has_preconditioned_air,
            "max_wingspan": self.max_wingspan,
            "max_length": self.max_length,
            "notes": self.notes,
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Gate':
        """Create a Gate instance from a dictionary.
        
        Args:
            data: Dictionary containing gate data
            
        Returns:
            A new Gate instance
        """
        gate = cls(
            gate_number=data["gate_number"],
            terminal=data["terminal"],
            status=GateStatus[data["status"]],
            aircraft_type_compatibility=data.get("aircraft_type_compatibility", []),
            gate_id=data["gate_id"]
        )
        
        gate.current_aircraft_id = data.get("current_aircraft_id")
        gate.assigned_flight_id = data.get("assigned_flight_id")
        
        if data.get("reservation_start"):
            gate.reservation_start = datetime.fromisoformat(data["reservation_start"])
        
        if data.get("reservation_end"):
            gate.reservation_end = datetime.fromisoformat(data["reservation_end"])
        
        gate.last_cleaned = datetime.fromisoformat(data["last_cleaned"])
        gate.has_jetway = data.get("has_jetway", True)
        gate.has_power_supply = data.get("has_power_supply", True)
        gate.has_preconditioned_air = data.get("has_preconditioned_air", True)
        gate.max_wingspan = data.get("max_wingspan", 0.0)
        gate.max_length = data.get("max_length", 0.0)
        gate.notes = data.get("notes", "")
        gate.last_updated = datetime.fromisoformat(data["last_updated"])
        
        return gate
    
    def __str__(self) -> str:
        """Return a string representation of the gate.
        
        Returns:
            String representation of the gate
        """
        return f"Gate {self.gate_number} (Terminal {self.terminal}), Status: {self.status.name}"