from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
import uuid

from .baggage_event import BaggageEvent, BaggageEventType
from .baggage_tag import BaggageTag
from .baggage_scanner import BaggageScanner


class BaggageSorter:
    """Class representing a baggage sorting system in the airport."""
    
    def __init__(self, 
                 sorter_id: Optional[str] = None,
                 location: str = "MAIN_TERMINAL",
                 capacity: int = 1000,
                 event_callback: Optional[Callable[[BaggageEvent], None]] = None):
        """Initialize a new baggage sorter.
        
        Args:
            sorter_id: Unique identifier for the sorter (generated if not provided)
            location: Location of the sorter in the airport
            capacity: Maximum number of bags the sorter can process per hour
            event_callback: Callback function to be called when a sort event occurs
        """
        self.sorter_id = sorter_id or str(uuid.uuid4())
        self.location = location
        self.capacity = capacity
        self.event_callback = event_callback
        self.status = "OPERATIONAL"
        self.current_load = 0
        self.bags_processed = 0
        self.last_maintenance = datetime.now()
        self.error_count = 0
        self.destinations = {}  # Maps destination codes to chute/cart assignments
        self.scanners: List[BaggageScanner] = []
    
    def register_scanner(self, scanner: BaggageScanner) -> None:
        """Register a scanner with this sorter.
        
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
        if event.event_type == BaggageEventType.SORTING:
            self.current_load += 1
            self.bags_processed += 1
            
            # Call the event callback if provided
            if self.event_callback:
                self.event_callback(event)
    
    def sort_baggage(self, bag_tag: BaggageTag) -> BaggageEvent:
        """Sort a baggage item and create a tracking event.
        
        Args:
            bag_tag: The baggage tag to sort
            
        Returns:
            The created baggage event
        """
        # Check if sorter is operational
        if self.status != "OPERATIONAL":
            raise RuntimeError(f"Sorter {self.sorter_id} is not operational. Current status: {self.status}")
        
        # Check if sorter is at capacity
        if self.current_load >= self.capacity:
            self.status = "AT_CAPACITY"
            raise RuntimeError(f"Sorter {self.sorter_id} is at capacity")
        
        # Determine the destination chute/cart
        destination = bag_tag.destination
        if destination not in self.destinations:
            # Assign a new chute/cart for this destination
            chute_number = len(self.destinations) + 1
            self.destinations[destination] = f"CHUTE_{chute_number}"
        
        chute = self.destinations[destination]
        
        # Create the sort event
        timestamp = datetime.now()
        event = BaggageEvent(
            bag_tag_id=bag_tag.tag_id,
            event_type=BaggageEventType.SORTING,
            location=self.location,
            timestamp=timestamp,
            details={
                "sorter_id": self.sorter_id,
                "destination": destination,
                "chute": chute,
                "special_handling": bag_tag.special_handling
            }
        )
        
        # Update bag tag status
        bag_tag.update_status("SORTED", self.location)
        
        # Update sorter statistics
        self.current_load += 1
        self.bags_processed += 1
        
        # Call the event callback if provided
        if self.event_callback:
            self.event_callback(event)
        
        return event
    
    def report_error(self, error_type: str, error_details: Dict[str, Any]) -> None:
        """Report an error with the sorter.
        
        Args:
            error_type: Type of error that occurred
            error_details: Details about the error
        """
        self.error_count += 1
        if self.error_count > 10:
            self.status = "NEEDS_MAINTENANCE"
        elif error_type == "JAM":
            self.status = "JAMMED"
        elif error_type == "OVERLOAD":
            self.status = "AT_CAPACITY"
    
    def perform_maintenance(self) -> None:
        """Perform maintenance on the sorter."""
        self.error_count = 0
        self.status = "OPERATIONAL"
        self.last_maintenance = datetime.now()
    
    def reset_load(self) -> None:
        """Reset the current load counter."""
        self.current_load = 0
        if self.status == "AT_CAPACITY":
            self.status = "OPERATIONAL"
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the sorter.
        
        Returns:
            Dictionary containing sorter statistics
        """
        return {
            "sorter_id": self.sorter_id,
            "location": self.location,
            "status": self.status,
            "capacity": self.capacity,
            "current_load": self.current_load,
            "bags_processed": self.bags_processed,
            "error_count": self.error_count,
            "last_maintenance": self.last_maintenance.isoformat(),
            "destinations": len(self.destinations),
            "scanners": len(self.scanners)
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the sorter to a dictionary representation.
        
        Returns:
            Dictionary representation of the sorter
        """
        return {
            "sorter_id": self.sorter_id,
            "location": self.location,
            "capacity": self.capacity,
            "status": self.status,
            "current_load": self.current_load,
            "bags_processed": self.bags_processed,
            "last_maintenance": self.last_maintenance.isoformat(),
            "error_count": self.error_count,
            "destinations": self.destinations,
            "scanners": [scanner.scanner_id for scanner in self.scanners]
        }
    
    def __str__(self) -> str:
        """Return a string representation of the sorter.
        
        Returns:
            String representation of the sorter
        """
        return f"BaggageSorter(id={self.sorter_id}, location={self.location}, " \
               f"status={self.status}, load={self.current_load}/{self.capacity})"