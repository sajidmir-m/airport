from typing import Dict, Any, Optional, List, Set, Callable, Tuple
from datetime import datetime
import json
import os
import uuid

from .baggage_event import BaggageEvent, BaggageEventType
from .baggage_tag import BaggageTag
from .baggage_scanner import BaggageScanner
from .baggage_sorter import BaggageSorter
from .baggage_carousel import BaggageCarousel


class BaggageTracker:
    """Main class for the baggage tracking system."""
    
    def __init__(self, data_directory: Optional[str] = None):
        """Initialize a new baggage tracker.
        
        Args:
            data_directory: Directory to store baggage tracking data
        """
        self.tracker_id = str(uuid.uuid4())
        self.data_directory = data_directory or os.path.join(os.getcwd(), "baggage_data")
        
        # Ensure data directory exists
        os.makedirs(self.data_directory, exist_ok=True)
        
        # Initialize storage
        self.tags: Dict[str, BaggageTag] = {}  # Maps tag_id to BaggageTag
        self.events: Dict[str, BaggageEvent] = {}  # Maps event_id to BaggageEvent
        self.tag_events: Dict[str, List[str]] = {}  # Maps tag_id to list of event_ids
        
        # Initialize equipment
        self.scanners: Dict[str, BaggageScanner] = {}  # Maps scanner_id to BaggageScanner
        self.sorters: Dict[str, BaggageSorter] = {}  # Maps sorter_id to BaggageSorter
        self.carousels: Dict[str, BaggageCarousel] = {}  # Maps carousel_id to BaggageCarousel
        
        # Initialize statistics
        self.stats = {
            "tags_created": 0,
            "events_recorded": 0,
            "missing_bags": 0,
            "damaged_bags": 0,
            "delayed_bags": 0,
            "last_update": datetime.now().isoformat()
        }
        
        # Load existing data if available
        self._load_data()
    
    def _load_data(self) -> None:
        """Load existing baggage tracking data from the data directory."""
        try:
            # Load tags
            tags_file = os.path.join(self.data_directory, "tags.json")
            if os.path.exists(tags_file):
                with open(tags_file, "r") as f:
                    tags_data = json.load(f)
                    for tag_data in tags_data:
                        tag = BaggageTag.from_dict(tag_data)
                        self.tags[tag.tag_id] = tag
            
            # Load events
            events_file = os.path.join(self.data_directory, "events.json")
            if os.path.exists(events_file):
                with open(events_file, "r") as f:
                    events_data = json.load(f)
                    for event_data in events_data:
                        event = BaggageEvent.from_dict(event_data)
                        self.events[event.event_id] = event
                        
                        # Update tag_events mapping
                        if event.bag_tag_id not in self.tag_events:
                            self.tag_events[event.bag_tag_id] = []
                        self.tag_events[event.bag_tag_id].append(event.event_id)
            
            # Load statistics
            stats_file = os.path.join(self.data_directory, "stats.json")
            if os.path.exists(stats_file):
                with open(stats_file, "r") as f:
                    self.stats = json.load(f)
        
        except Exception as e:
            print(f"Error loading baggage tracking data: {e}")
    
    def _save_data(self) -> None:
        """Save baggage tracking data to the data directory."""
        try:
            # Save tags
            tags_data = [tag.to_dict() for tag in self.tags.values()]
            tags_file = os.path.join(self.data_directory, "tags.json")
            with open(tags_file, "w") as f:
                json.dump(tags_data, f, indent=2)
            
            # Save events
            events_data = [event.to_dict() for event in self.events.values()]
            events_file = os.path.join(self.data_directory, "events.json")
            with open(events_file, "w") as f:
                json.dump(events_data, f, indent=2)
            
            # Save statistics
            self.stats["last_update"] = datetime.now().isoformat()
            stats_file = os.path.join(self.data_directory, "stats.json")
            with open(stats_file, "w") as f:
                json.dump(self.stats, f, indent=2)
        
        except Exception as e:
            print(f"Error saving baggage tracking data: {e}")
    
    def register_scanner(self, scanner: BaggageScanner) -> None:
        """Register a scanner with the tracking system.
        
        Args:
            scanner: The scanner to register
        """
        scanner.event_callback = self._handle_event
        self.scanners[scanner.scanner_id] = scanner
    
    def register_sorter(self, sorter: BaggageSorter) -> None:
        """Register a sorter with the tracking system.
        
        Args:
            sorter: The sorter to register
        """
        sorter.event_callback = self._handle_event
        self.sorters[sorter.sorter_id] = sorter
    
    def register_carousel(self, carousel: BaggageCarousel) -> None:
        """Register a carousel with the tracking system.
        
        Args:
            carousel: The carousel to register
        """
        carousel.event_callback = self._handle_event
        self.carousels[carousel.carousel_id] = carousel
    
    def _handle_event(self, event: BaggageEvent) -> None:
        """Handle a baggage event from a registered component.
        
        Args:
            event: The event to handle
        """
        # Store the event
        self.events[event.event_id] = event
        
        # Update tag_events mapping
        if event.bag_tag_id not in self.tag_events:
            self.tag_events[event.bag_tag_id] = []
        self.tag_events[event.bag_tag_id].append(event.event_id)
        
        # Update statistics
        self.stats["events_recorded"] += 1
        
        if event.event_type == BaggageEventType.MISSING:
            self.stats["missing_bags"] += 1
        elif event.event_type == BaggageEventType.DAMAGED:
            self.stats["damaged_bags"] += 1
        elif event.event_type == BaggageEventType.DELAYED:
            self.stats["delayed_bags"] += 1
        
        # Save data periodically (could be optimized in a real system)
        if self.stats["events_recorded"] % 10 == 0:
            self._save_data()
    
    def create_baggage_tag(self, 
                          passenger_name: str,
                          flight_number: str,
                          origin: str,
                          destination: str,
                          pnr: Optional[str] = None,
                          weight: Optional[float] = None,
                          dimensions: Optional[Dict[str, float]] = None,
                          special_handling: Optional[List[str]] = None) -> BaggageTag:
        """Create a new baggage tag.
        
        Args:
            passenger_name: Name of the passenger who owns the baggage
            flight_number: Flight number for the baggage's journey
            origin: Origin airport code
            destination: Destination airport code
            pnr: Passenger Name Record (booking reference)
            weight: Weight of the baggage in kg
            dimensions: Dimensions of the baggage (width, height, depth) in cm
            special_handling: List of special handling codes (e.g., FRAGILE, HEAVY)
            
        Returns:
            The created baggage tag
        """
        # Create the tag
        tag = BaggageTag(
            passenger_name=passenger_name,
            flight_number=flight_number,
            origin=origin,
            destination=destination,
            pnr=pnr,
            weight=weight,
            dimensions=dimensions,
            special_handling=special_handling
        )
        
        # Store the tag
        self.tags[tag.tag_id] = tag
        
        # Create a check-in event
        event = BaggageEvent(
            bag_tag_id=tag.tag_id,
            event_type=BaggageEventType.CHECK_IN,
            location=origin,
            details={
                "passenger_name": passenger_name,
                "flight_number": flight_number,
                "pnr": pnr
            }
        )
        
        # Handle the event
        self._handle_event(event)
        
        # Update statistics
        self.stats["tags_created"] += 1
        
        return tag
    
    def get_baggage_tag(self, tag_id: str) -> Optional[BaggageTag]:
        """Get a baggage tag by its ID.
        
        Args:
            tag_id: The ID of the baggage tag to get
            
        Returns:
            The baggage tag or None if not found
        """
        return self.tags.get(tag_id)
    
    def get_baggage_history(self, tag_id: str) -> List[BaggageEvent]:
        """Get the history of events for a baggage tag.
        
        Args:
            tag_id: The ID of the baggage tag to get history for
            
        Returns:
            List of events for the baggage tag, sorted by timestamp
        """
        if tag_id not in self.tag_events:
            return []
        
        events = [self.events[event_id] for event_id in self.tag_events[tag_id]]
        return sorted(events, key=lambda e: e.timestamp)
    
    def report_missing_baggage(self, tag_id: str, location: str, details: Optional[Dict[str, Any]] = None) -> BaggageEvent:
        """Report a baggage item as missing.
        
        Args:
            tag_id: The ID of the missing baggage tag
            location: The location where the baggage was reported missing
            details: Additional details about the missing baggage
            
        Returns:
            The created missing baggage event
        """
        # Check if the tag exists
        if tag_id not in self.tags:
            raise ValueError(f"Baggage tag {tag_id} not found")
        
        # Get the tag
        tag = self.tags[tag_id]
        
        # Create the missing event
        event = BaggageEvent(
            bag_tag_id=tag_id,
            event_type=BaggageEventType.MISSING,
            location=location,
            details=details or {}
        )
        
        # Update tag status
        tag.update_status("MISSING", location)
        
        # Handle the event
        self._handle_event(event)
        
        return event
    
    def report_found_baggage(self, tag_id: str, location: str, details: Optional[Dict[str, Any]] = None) -> BaggageEvent:
        """Report a missing baggage item as found.
        
        Args:
            tag_id: The ID of the found baggage tag
            location: The location where the baggage was found
            details: Additional details about the found baggage
            
        Returns:
            The created found baggage event
        """
        # Check if the tag exists
        if tag_id not in self.tags:
            raise ValueError(f"Baggage tag {tag_id} not found")
        
        # Get the tag
        tag = self.tags[tag_id]
        
        # Check if the tag was missing
        if tag.status != "MISSING":
            raise ValueError(f"Baggage tag {tag_id} is not marked as missing")
        
        # Create the found event
        event = BaggageEvent(
            bag_tag_id=tag_id,
            event_type=BaggageEventType.FOUND,
            location=location,
            details=details or {}
        )
        
        # Update tag status
        tag.update_status("FOUND", location)
        
        # Handle the event
        self._handle_event(event)
        
        return event
    
    def search_baggage(self, **kwargs) -> List[BaggageTag]:
        """Search for baggage tags matching the given criteria.
        
        Args:
            **kwargs: Search criteria (e.g., passenger_name, flight_number, status)
            
        Returns:
            List of matching baggage tags
        """
        results = []
        
        for tag in self.tags.values():
            match = True
            
            for key, value in kwargs.items():
                if hasattr(tag, key):
                    tag_value = getattr(tag, key)
                    
                    # Handle string case-insensitive matching
                    if isinstance(tag_value, str) and isinstance(value, str):
                        if value.lower() not in tag_value.lower():
                            match = False
                            break
                    # Handle exact matching for other types
                    elif tag_value != value:
                        match = False
                        break
                else:
                    match = False
                    break
            
            if match:
                results.append(tag)
        
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about the baggage tracking system.
        
        Returns:
            Dictionary containing system statistics
        """
        # Update statistics with current counts
        self.stats.update({
            "total_tags": len(self.tags),
            "total_events": len(self.events),
            "active_scanners": len(self.scanners),
            "active_sorters": len(self.sorters),
            "active_carousels": len(self.carousels),
            "last_update": datetime.now().isoformat()
        })
        
        return self.stats
    
    def get_equipment_status(self) -> Dict[str, Dict[str, Any]]:
        """Get the status of all registered equipment.
        
        Returns:
            Dictionary containing equipment status
        """
        status = {
            "scanners": {},
            "sorters": {},
            "carousels": {}
        }
        
        for scanner_id, scanner in self.scanners.items():
            status["scanners"][scanner_id] = {
                "location": scanner.location,
                "type": scanner.scanner_type,
                "status": scanner.status,
                "scan_count": scanner.scan_count
            }
        
        for sorter_id, sorter in self.sorters.items():
            status["sorters"][sorter_id] = {
                "location": sorter.location,
                "status": sorter.status,
                "capacity": sorter.capacity,
                "current_load": sorter.current_load,
                "bags_processed": sorter.bags_processed
            }
        
        for carousel_id, carousel in self.carousels.items():
            status["carousels"][carousel_id] = {
                "location": carousel.location,
                "number": carousel.carousel_number,
                "status": carousel.status,
                "capacity": carousel.capacity,
                "current_load": carousel.current_load,
                "assigned_flights": carousel.assigned_flights
            }
        
        return status
    
    def save(self) -> None:
        """Save the current state of the baggage tracking system."""
        self._save_data()
    
    def __str__(self) -> str:
        """Return a string representation of the baggage tracker.
        
        Returns:
            String representation of the baggage tracker
        """
        return f"BaggageTracker(tags={len(self.tags)}, events={len(self.events)}, " \
               f"scanners={len(self.scanners)}, sorters={len(self.sorters)}, " \
               f"carousels={len(self.carousels)})"