from typing import Dict, Any, Optional, List, Set, Callable
from datetime import datetime
import uuid

from .baggage_event import BaggageEvent, BaggageEventType
from .baggage_tag import BaggageTag
from .baggage_scanner import BaggageScanner


class BaggageCarousel:
    """Class representing a baggage carousel in the airport."""
    
    def __init__(self, 
                 carousel_id: Optional[str] = None,
                 location: str = "ARRIVALS",
                 carousel_number: int = 1,
                 capacity: int = 100,
                 event_callback: Optional[Callable[[BaggageEvent], None]] = None):
        """Initialize a new baggage carousel.
        
        Args:
            carousel_id: Unique identifier for the carousel (generated if not provided)
            location: Location of the carousel in the airport
            carousel_number: The display number of the carousel
            capacity: Maximum number of bags the carousel can hold
            event_callback: Callback function to be called when a carousel event occurs
        """
        self.carousel_id = carousel_id or str(uuid.uuid4())
        self.location = location
        self.carousel_number = carousel_number
        self.capacity = capacity
        self.event_callback = event_callback
        self.status = "OPERATIONAL"
        self.current_load = 0
        self.active_bags: Set[str] = set()  # Set of bag tag IDs currently on the carousel
        self.assigned_flights: List[str] = []  # List of flight numbers assigned to this carousel
        self.last_maintenance = datetime.now()
        self.error_count = 0
        self.scanners: List[BaggageScanner] = []
    
    def register_scanner(self, scanner: BaggageScanner) -> None:
        """Register a scanner with this carousel.
        
        Args:
            scanner: The scanner to register
        """
        scanner.event_callback = self._handle_scan_event
        self.scanners.append(scanner)
    
    def _handle_scan_event(self, event: BaggageEvent) -> None:
        """Handle a scan event from a registered scanner.
        
        Args:
            event: The scan event to handle
        """
        if event.event_type == BaggageEventType.CAROUSEL:
            self.active_bags.add(event.bag_tag_id)
            self.current_load += 1
        elif event.event_type == BaggageEventType.PICKUP:
            if event.bag_tag_id in self.active_bags:
                self.active_bags.remove(event.bag_tag_id)
                self.current_load -= 1
        
        # Call the event callback if provided
        if self.event_callback:
            self.event_callback(event)
    
    def assign_flight(self, flight_number: str) -> None:
        """Assign a flight to this carousel.
        
        Args:
            flight_number: The flight number to assign
        """
        if flight_number not in self.assigned_flights:
            self.assigned_flights.append(flight_number)
    
    def unassign_flight(self, flight_number: str) -> None:
        """Unassign a flight from this carousel.
        
        Args:
            flight_number: The flight number to unassign
        """
        if flight_number in self.assigned_flights:
            self.assigned_flights.remove(flight_number)
    
    def add_baggage(self, bag_tag: BaggageTag) -> BaggageEvent:
        """Add a baggage item to the carousel and create a tracking event.
        
        Args:
            bag_tag: The baggage tag to add
            
        Returns:
            The created baggage event
        """
        # Check if carousel is operational
        if self.status != "OPERATIONAL":
            raise RuntimeError(f"Carousel {self.carousel_id} is not operational. Current status: {self.status}")
        
        # Check if carousel is at capacity
        if self.current_load >= self.capacity:
            self.status = "AT_CAPACITY"
            raise RuntimeError(f"Carousel {self.carousel_id} is at capacity")
        
        # Check if the bag's flight is assigned to this carousel
        if bag_tag.flight_number not in self.assigned_flights and self.assigned_flights:
            raise ValueError(f"Flight {bag_tag.flight_number} is not assigned to carousel {self.carousel_number}")
        
        # Create the carousel event
        timestamp = datetime.now()
        event = BaggageEvent(
            bag_tag_id=bag_tag.tag_id,
            event_type=BaggageEventType.CAROUSEL,
            location=self.location,
            timestamp=timestamp,
            details={
                "carousel_id": self.carousel_id,
                "carousel_number": self.carousel_number,
                "flight_number": bag_tag.flight_number
            }
        )
        
        # Update bag tag status
        bag_tag.update_status("ON_CAROUSEL", self.location)
        
        # Update carousel statistics
        self.active_bags.add(bag_tag.tag_id)
        self.current_load += 1
        
        # Call the event callback if provided
        if self.event_callback:
            self.event_callback(event)
        
        return event
    
    def remove_baggage(self, bag_tag: BaggageTag) -> Optional[BaggageEvent]:
        """Remove a baggage item from the carousel and create a tracking event.
        
        Args:
            bag_tag: The baggage tag to remove
            
        Returns:
            The created baggage event or None if the bag was not on the carousel
        """
        # Check if the bag is on the carousel
        if bag_tag.tag_id not in self.active_bags:
            return None
        
        # Create the pickup event
        timestamp = datetime.now()
        event = BaggageEvent(
            bag_tag_id=bag_tag.tag_id,
            event_type=BaggageEventType.PICKUP,
            location=self.location,
            timestamp=timestamp,
            details={
                "carousel_id": self.carousel_id,
                "carousel_number": self.carousel_number
            }
        )
        
        # Update bag tag status
        bag_tag.update_status("PICKED_UP", self.location)
        
        # Update carousel statistics
        self.active_bags.remove(bag_tag.tag_id)
        self.current_load -= 1
        
        # Call the event callback if provided
        if self.event_callback:
            self.event_callback(event)
        
        return event
    
    def report_error(self, error_type: str, error_details: Dict[str, Any]) -> None:
        """Report an error with the carousel.
        
        Args:
            error_type: Type of error that occurred
            error_details: Details about the error
        """
        self.error_count += 1
        if self.error_count > 5:
            self.status = "NEEDS_MAINTENANCE"
        elif error_type == "JAM":
            self.status = "JAMMED"
        elif error_type == "OVERLOAD":
            self.status = "AT_CAPACITY"
    
    def perform_maintenance(self) -> None:
        """Perform maintenance on the carousel."""
        self.error_count = 0
        self.status = "OPERATIONAL"
        self.last_maintenance = datetime.now()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the carousel.
        
        Returns:
            Dictionary containing carousel statistics
        """
        return {
            "carousel_id": self.carousel_id,
            "location": self.location,
            "carousel_number": self.carousel_number,
            "status": self.status,
            "capacity": self.capacity,
            "current_load": self.current_load,
            "active_bags": len(self.active_bags),
            "assigned_flights": self.assigned_flights,
            "error_count": self.error_count,
            "last_maintenance": self.last_maintenance.isoformat(),
            "scanners": len(self.scanners)
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the carousel to a dictionary representation.
        
        Returns:
            Dictionary representation of the carousel
        """
        return {
            "carousel_id": self.carousel_id,
            "location": self.location,
            "carousel_number": self.carousel_number,
            "capacity": self.capacity,
            "status": self.status,
            "current_load": self.current_load,
            "active_bags": list(self.active_bags),
            "assigned_flights": self.assigned_flights,
            "last_maintenance": self.last_maintenance.isoformat(),
            "error_count": self.error_count,
            "scanners": [scanner.scanner_id for scanner in self.scanners]
        }
    
    def __str__(self) -> str:
        """Return a string representation of the carousel.
        
        Returns:
            String representation of the carousel
        """
        return f"BaggageCarousel(id={self.carousel_id}, number={self.carousel_number}, " \
               f"location={self.location}, status={self.status}, load={self.current_load}/{self.capacity})"