from datetime import datetime
from typing import Dict, Any, Optional, List
import uuid
import re


class BaggageTag:
    """Class representing a baggage tag in the tracking system."""
    
    def __init__(self, 
                 passenger_name: str,
                 flight_number: str,
                 origin: str,
                 destination: str,
                 tag_id: Optional[str] = None,
                 pnr: Optional[str] = None,
                 weight: Optional[float] = None,
                 dimensions: Optional[Dict[str, float]] = None,
                 special_handling: Optional[List[str]] = None,
                 creation_time: Optional[datetime] = None):
        """Initialize a new baggage tag.
        
        Args:
            passenger_name: Name of the passenger who owns the baggage
            flight_number: Flight number for the baggage's journey
            origin: Origin airport code
            destination: Destination airport code
            tag_id: Unique identifier for the tag (generated if not provided)
            pnr: Passenger Name Record (booking reference)
            weight: Weight of the baggage in kg
            dimensions: Dimensions of the baggage (width, height, depth) in cm
            special_handling: List of special handling codes (e.g., FRAGILE, HEAVY)
            creation_time: Time when the tag was created (defaults to current time)
        """
        self.tag_id = tag_id or self._generate_tag_id(origin, destination)
        self.passenger_name = passenger_name
        self.flight_number = flight_number
        self.origin = origin
        self.destination = destination
        self.pnr = pnr
        self.weight = weight
        self.dimensions = dimensions or {}
        self.special_handling = special_handling or []
        self.creation_time = creation_time or datetime.now()
        self.status = "CHECKED_IN"
        self.current_location = origin
        self.last_scan_time = self.creation_time
        self.last_scan_location = origin
    
    def _generate_tag_id(self, origin: str, destination: str) -> str:
        """Generate a unique tag ID based on origin, destination, and a random component.
        
        Args:
            origin: Origin airport code
            destination: Destination airport code
            
        Returns:
            A unique tag ID string
        """
        # Format: [Origin][Destination][Year][Month][Day][Random6Digits]
        now = datetime.now()
        random_component = str(uuid.uuid4().int)[:6]
        return f"{origin}{destination}{now.year % 100:02d}{now.month:02d}{now.day:02d}{random_component}"
    
    def update_status(self, new_status: str, location: str) -> None:
        """Update the status and location of the baggage.
        
        Args:
            new_status: New status of the baggage
            location: Current location of the baggage
        """
        self.status = new_status
        self.current_location = location
        self.last_scan_time = datetime.now()
        self.last_scan_location = location
    
    def add_special_handling(self, code: str) -> None:
        """Add a special handling code to the baggage.
        
        Args:
            code: Special handling code to add
        """
        if code not in self.special_handling:
            self.special_handling.append(code)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the baggage tag to a dictionary representation.
        
        Returns:
            Dictionary representation of the baggage tag
        """
        return {
            "tag_id": self.tag_id,
            "passenger_name": self.passenger_name,
            "flight_number": self.flight_number,
            "origin": self.origin,
            "destination": self.destination,
            "pnr": self.pnr,
            "weight": self.weight,
            "dimensions": self.dimensions,
            "special_handling": self.special_handling,
            "creation_time": self.creation_time.isoformat(),
            "status": self.status,
            "current_location": self.current_location,
            "last_scan_time": self.last_scan_time.isoformat(),
            "last_scan_location": self.last_scan_location
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaggageTag':
        """Create a BaggageTag instance from a dictionary.
        
        Args:
            data: Dictionary containing tag data
            
        Returns:
            A new BaggageTag instance
        """
        tag = cls(
            passenger_name=data["passenger_name"],
            flight_number=data["flight_number"],
            origin=data["origin"],
            destination=data["destination"],
            tag_id=data["tag_id"],
            pnr=data.get("pnr"),
            weight=data.get("weight"),
            dimensions=data.get("dimensions"),
            special_handling=data.get("special_handling"),
            creation_time=datetime.fromisoformat(data["creation_time"])
        )
        tag.status = data["status"]
        tag.current_location = data["current_location"]
        tag.last_scan_time = datetime.fromisoformat(data["last_scan_time"])
        tag.last_scan_location = data["last_scan_location"]
        return tag
    
    @staticmethod
    def validate_tag_id(tag_id: str) -> bool:
        """Validate if a string is a valid baggage tag ID.
        
        Args:
            tag_id: The tag ID to validate
            
        Returns:
            True if the tag ID is valid, False otherwise
        """
        # Tag ID format: [Origin(3)][Destination(3)][Year(2)][Month(2)][Day(2)][Random(6)]
        pattern = r'^[A-Z]{3}[A-Z]{3}\d{2}\d{2}\d{2}\d{6}$'
        return bool(re.match(pattern, tag_id))
    
    def __str__(self) -> str:
        """Return a string representation of the baggage tag.
        
        Returns:
            String representation of the baggage tag
        """
        return f"BaggageTag(id={self.tag_id}, passenger={self.passenger_name}, " \
               f"flight={self.flight_number}, status={self.status})"