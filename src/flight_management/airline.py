from typing import Dict, Any, List, Optional
import uuid
from datetime import datetime


class Airline:
    """Class representing an airline in the airport system."""
    
    def __init__(self, 
                 code: str,
                 name: str,
                 country: str,
                 logo_url: Optional[str] = None,
                 contact_email: Optional[str] = None,
                 contact_phone: Optional[str] = None,
                 airline_id: Optional[str] = None):
        """Initialize a new airline.
        
        Args:
            code: The airline code (e.g., "AA" for American Airlines)
            name: The full name of the airline
            country: The country where the airline is based
            logo_url: URL to the airline's logo
            contact_email: Contact email for the airline
            contact_phone: Contact phone number for the airline
            airline_id: Unique identifier for the airline (generated if not provided)
        """
        self.airline_id = airline_id or str(uuid.uuid4())
        self.code = code
        self.name = name
        self.country = country
        self.logo_url = logo_url
        self.contact_email = contact_email
        self.contact_phone = contact_phone
        self.fleet_size = 0
        self.active_flights: List[str] = []  # List of active flight IDs
        self.alliance = None  # Airline alliance (e.g., Star Alliance, OneWorld)
        self.terminals: List[str] = []  # List of terminals used by this airline
        self.check_in_counters: List[str] = []  # List of check-in counter IDs
        self.gates: List[str] = []  # List of gate IDs
        self.status = "ACTIVE"  # ACTIVE, SUSPENDED, INACTIVE
        self.notes = ""
        self.last_updated = datetime.now()
    
    def update_fleet_size(self, size: int) -> None:
        """Update the fleet size for this airline.
        
        Args:
            size: The new fleet size
        """
        self.fleet_size = size
        self.last_updated = datetime.now()
    
    def add_active_flight(self, flight_id: str) -> None:
        """Add a flight to the list of active flights.
        
        Args:
            flight_id: The ID of the flight to add
        """
        if flight_id not in self.active_flights:
            self.active_flights.append(flight_id)
            self.last_updated = datetime.now()
    
    def remove_active_flight(self, flight_id: str) -> bool:
        """Remove a flight from the list of active flights.
        
        Args:
            flight_id: The ID of the flight to remove
            
        Returns:
            True if the flight was removed, False if not found
        """
        if flight_id in self.active_flights:
            self.active_flights.remove(flight_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def set_alliance(self, alliance: Optional[str]) -> None:
        """Set the airline alliance.
        
        Args:
            alliance: The name of the alliance, or None if not in an alliance
        """
        self.alliance = alliance
        self.last_updated = datetime.now()
    
    def add_terminal(self, terminal: str) -> None:
        """Add a terminal used by this airline.
        
        Args:
            terminal: The terminal identifier
        """
        if terminal not in self.terminals:
            self.terminals.append(terminal)
            self.last_updated = datetime.now()
    
    def remove_terminal(self, terminal: str) -> bool:
        """Remove a terminal from the list of terminals used by this airline.
        
        Args:
            terminal: The terminal identifier to remove
            
        Returns:
            True if the terminal was removed, False if not found
        """
        if terminal in self.terminals:
            self.terminals.remove(terminal)
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_check_in_counter(self, counter_id: str) -> None:
        """Add a check-in counter used by this airline.
        
        Args:
            counter_id: The check-in counter identifier
        """
        if counter_id not in self.check_in_counters:
            self.check_in_counters.append(counter_id)
            self.last_updated = datetime.now()
    
    def remove_check_in_counter(self, counter_id: str) -> bool:
        """Remove a check-in counter from the list used by this airline.
        
        Args:
            counter_id: The check-in counter identifier to remove
            
        Returns:
            True if the counter was removed, False if not found
        """
        if counter_id in self.check_in_counters:
            self.check_in_counters.remove(counter_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_gate(self, gate_id: str) -> None:
        """Add a gate used by this airline.
        
        Args:
            gate_id: The gate identifier
        """
        if gate_id not in self.gates:
            self.gates.append(gate_id)
            self.last_updated = datetime.now()
    
    def remove_gate(self, gate_id: str) -> bool:
        """Remove a gate from the list used by this airline.
        
        Args:
            gate_id: The gate identifier to remove
            
        Returns:
            True if the gate was removed, False if not found
        """
        if gate_id in self.gates:
            self.gates.remove(gate_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def set_status(self, status: str) -> None:
        """Set the status of the airline.
        
        Args:
            status: The new status (ACTIVE, SUSPENDED, INACTIVE)
        """
        valid_statuses = ["ACTIVE", "SUSPENDED", "INACTIVE"]
        if status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of {valid_statuses}")
        
        self.status = status
        self.last_updated = datetime.now()
    
    def add_note(self, note: str) -> None:
        """Add a note to the airline's record.
        
        Args:
            note: The note to add
        """
        self.notes = f"{datetime.now().isoformat()}: {note}\n{self.notes}"
        self.last_updated = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the airline to a dictionary representation.
        
        Returns:
            Dictionary representation of the airline
        """
        return {
            "airline_id": self.airline_id,
            "code": self.code,
            "name": self.name,
            "country": self.country,
            "logo_url": self.logo_url,
            "contact_email": self.contact_email,
            "contact_phone": self.contact_phone,
            "fleet_size": self.fleet_size,
            "active_flights": self.active_flights,
            "alliance": self.alliance,
            "terminals": self.terminals,
            "check_in_counters": self.check_in_counters,
            "gates": self.gates,
            "status": self.status,
            "notes": self.notes,
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Airline':
        """Create an Airline instance from a dictionary.
        
        Args:
            data: Dictionary containing airline data
            
        Returns:
            A new Airline instance
        """
        airline = cls(
            code=data["code"],
            name=data["name"],
            country=data["country"],
            logo_url=data.get("logo_url"),
            contact_email=data.get("contact_email"),
            contact_phone=data.get("contact_phone"),
            airline_id=data["airline_id"]
        )
        
        airline.fleet_size = data.get("fleet_size", 0)
        airline.active_flights = data.get("active_flights", [])
        airline.alliance = data.get("alliance")
        airline.terminals = data.get("terminals", [])
        airline.check_in_counters = data.get("check_in_counters", [])
        airline.gates = data.get("gates", [])
        airline.status = data.get("status", "ACTIVE")
        airline.notes = data.get("notes", "")
        airline.last_updated = datetime.fromisoformat(data["last_updated"])
        
        return airline
    
    def __str__(self) -> str:
        """Return a string representation of the airline.
        
        Returns:
            String representation of the airline
        """
        return f"{self.code} - {self.name} ({self.country}), Status: {self.status}"