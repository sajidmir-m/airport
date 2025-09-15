from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
import uuid

from .baggage_event import BaggageEvent, BaggageEventType
from .baggage_tag import BaggageTag


class BaggageScanner:
    """Class representing a baggage scanner in the tracking system."""
    
    def __init__(self, 
                 scanner_id: Optional[str] = None,
                 location: str = "UNKNOWN",
                 scanner_type: str = "STANDARD",
                 event_callback: Optional[Callable[[BaggageEvent], None]] = None):
        """Initialize a new baggage scanner.
        
        Args:
            scanner_id: Unique identifier for the scanner (generated if not provided)
            location: Location of the scanner in the airport
            scanner_type: Type of scanner (e.g., STANDARD, SECURITY, SORTATION)
            event_callback: Callback function to be called when a scan event occurs
        """
        self.scanner_id = scanner_id or str(uuid.uuid4())
        self.location = location
        self.scanner_type = scanner_type
        self.event_callback = event_callback
        self.last_scan_time = None
        self.scan_count = 0
        self.status = "OPERATIONAL"
        self.error_count = 0
        self.last_maintenance = datetime.now()
    
    def scan_baggage(self, 
                     bag_tag: BaggageTag, 
                     event_type: BaggageEventType, 
                     details: Optional[Dict[str, Any]] = None) -> BaggageEvent:
        """Scan a baggage item and create a tracking event.
        
        Args:
            bag_tag: The baggage tag to scan
            event_type: The type of event to record
            details: Additional details about the scan event
            
        Returns:
            The created baggage event
        """
        # Update scanner statistics
        self.last_scan_time = datetime.now()
        self.scan_count += 1
        
        # Create the event
        event = BaggageEvent(
            bag_tag_id=bag_tag.tag_id,
            event_type=event_type,
            location=self.location,
            timestamp=self.last_scan_time,
            details=details or {}
        )
        
        # Update the bag tag status based on event type
        status_mapping = {
            BaggageEventType.CHECK_IN: "CHECKED_IN",
            BaggageEventType.SECURITY_SCREENING: "SCREENED",
            BaggageEventType.SORTING: "SORTED",
            BaggageEventType.LOADING: "LOADED",
            BaggageEventType.UNLOADING: "UNLOADED",
            BaggageEventType.TRANSFER: "TRANSFER",
            BaggageEventType.CAROUSEL: "ON_CAROUSEL",
            BaggageEventType.PICKUP: "PICKED_UP",
            BaggageEventType.MISSING: "MISSING",
            BaggageEventType.FOUND: "FOUND",
            BaggageEventType.DAMAGED: "DAMAGED",
            BaggageEventType.DELAYED: "DELAYED",
            BaggageEventType.CUSTOMS: "IN_CUSTOMS",
            BaggageEventType.STORAGE: "IN_STORAGE",
            BaggageEventType.DELIVERY: "OUT_FOR_DELIVERY"
        }
        
        if event_type in status_mapping:
            bag_tag.update_status(status_mapping[event_type], self.location)
        
        # Call the event callback if provided
        if self.event_callback:
            self.event_callback(event)
        
        return event
    
    def scan_barcode(self, barcode: str, event_type: BaggageEventType) -> Optional[BaggageEvent]:
        """Scan a baggage barcode and create a tracking event.
        
        This method is meant to be overridden by implementations that can
        look up a bag tag from a barcode.
        
        Args:
            barcode: The barcode to scan
            event_type: The type of event to record
            
        Returns:
            The created baggage event or None if the barcode is invalid
        """
        # This is a placeholder that would be implemented in a real system
        # where the barcode can be used to look up the bag tag
        return None
    
    def report_error(self, error_type: str, error_details: Dict[str, Any]) -> None:
        """Report an error with the scanner.
        
        Args:
            error_type: Type of error that occurred
            error_details: Details about the error
        """
        self.error_count += 1
        if self.error_count > 5:
            self.status = "NEEDS_MAINTENANCE"
    
    def perform_maintenance(self) -> None:
        """Perform maintenance on the scanner."""
        self.error_count = 0
        self.status = "OPERATIONAL"
        self.last_maintenance = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the scanner to a dictionary representation.
        
        Returns:
            Dictionary representation of the scanner
        """
        return {
            "scanner_id": self.scanner_id,
            "location": self.location,
            "scanner_type": self.scanner_type,
            "last_scan_time": self.last_scan_time.isoformat() if self.last_scan_time else None,
            "scan_count": self.scan_count,
            "status": self.status,
            "error_count": self.error_count,
            "last_maintenance": self.last_maintenance.isoformat()
        }
    
    def __str__(self) -> str:
        """Return a string representation of the scanner.
        
        Returns:
            String representation of the scanner
        """
        return f"BaggageScanner(id={self.scanner_id}, location={self.location}, " \
               f"type={self.scanner_type}, status={self.status})"