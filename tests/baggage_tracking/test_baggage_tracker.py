import unittest
from unittest.mock import patch, MagicMock
import os
import tempfile
import shutil
from datetime import datetime

from src.baggage_tracking.baggage_tracker import BaggageTracker
from src.baggage_tracking.baggage_tag import BaggageTag
from src.baggage_tracking.baggage_event import BaggageEvent, BaggageEventType
from src.baggage_tracking.baggage_scanner import BaggageScanner
from src.baggage_tracking.baggage_sorter import BaggageSorter
from src.baggage_tracking.baggage_carousel import BaggageCarousel


class TestBaggageTracker(unittest.TestCase):
    
    def setUp(self):
        # Create a temporary directory for test data
        self.test_data_dir = tempfile.mkdtemp()
        self.tracker = BaggageTracker(data_directory=self.test_data_dir)
    
    def tearDown(self):
        # Remove the temporary directory after tests
        shutil.rmtree(self.test_data_dir)
    
    def test_create_baggage_tag(self):
        # Test creating a baggage tag
        tag = self.tracker.create_baggage_tag(
            passenger_name="John Doe",
            flight_number="AA123",
            origin="JFK",
            destination="LAX",
            pnr="ABC123",
            weight=23.5,
            dimensions={"width": 55, "height": 40, "depth": 20},
            special_handling=["FRAGILE"]
        )
        
        # Verify the tag was created correctly
        self.assertIsNotNone(tag)
        self.assertEqual(tag.passenger_name, "John Doe")
        self.assertEqual(tag.flight_number, "AA123")
        self.assertEqual(tag.origin, "JFK")
        self.assertEqual(tag.destination, "LAX")
        self.assertEqual(tag.pnr, "ABC123")
        self.assertEqual(tag.weight, 23.5)
        self.assertEqual(tag.dimensions, {"width": 55, "height": 40, "depth": 20})
        self.assertEqual(tag.special_handling, ["FRAGILE"])
        self.assertEqual(tag.status, "CHECKED_IN")
        
        # Verify the tag was stored in the tracker
        self.assertIn(tag.tag_id, self.tracker.tags)
        
        # Verify a check-in event was created
        self.assertEqual(len(self.tracker.tag_events[tag.tag_id]), 1)
        event_id = self.tracker.tag_events[tag.tag_id][0]
        event = self.tracker.events[event_id]
        self.assertEqual(event.event_type, BaggageEventType.CHECK_IN)
    
    def test_get_baggage_tag(self):
        # Create a tag
        tag = self.tracker.create_baggage_tag(
            passenger_name="Jane Smith",
            flight_number="BA456",
            origin="LHR",
            destination="SFO"
        )
        
        # Test retrieving the tag
        retrieved_tag = self.tracker.get_baggage_tag(tag.tag_id)
        self.assertEqual(retrieved_tag, tag)
        
        # Test retrieving a non-existent tag
        non_existent_tag = self.tracker.get_baggage_tag("non-existent-id")
        self.assertIsNone(non_existent_tag)
    
    def test_get_baggage_history(self):
        # Create a tag
        tag = self.tracker.create_baggage_tag(
            passenger_name="Bob Johnson",
            flight_number="DL789",
            origin="ATL",
            destination="ORD"
        )
        
        # Create a scanner and register it
        scanner = BaggageScanner(location="SECURITY_CHECKPOINT")
        self.tracker.register_scanner(scanner)
        
        # Create some events using the scanner
        scanner.scan_baggage(tag, BaggageEventType.SECURITY_SCREENING)
        scanner.scan_baggage(tag, BaggageEventType.SORTING)
        
        # Test retrieving the history
        history = self.tracker.get_baggage_history(tag.tag_id)
        self.assertEqual(len(history), 3)  # CHECK_IN + 2 scanner events
        self.assertEqual(history[0].event_type, BaggageEventType.CHECK_IN)
        self.assertEqual(history[1].event_type, BaggageEventType.SECURITY_SCREENING)
        self.assertEqual(history[2].event_type, BaggageEventType.SORTING)
    
    def test_report_missing_and_found_baggage(self):
        # Create a tag
        tag = self.tracker.create_baggage_tag(
            passenger_name="Alice Brown",
            flight_number="UA456",
            origin="SFO",
            destination="DEN"
        )
        
        # Report the baggage as missing
        missing_event = self.tracker.report_missing_baggage(
            tag_id=tag.tag_id,
            location="DEN",
            details={"reported_by": "Passenger", "description": "Black suitcase"}
        )
        
        # Verify the missing event
        self.assertEqual(missing_event.event_type, BaggageEventType.MISSING)
        self.assertEqual(missing_event.location, "DEN")
        
        # Verify the tag status was updated
        updated_tag = self.tracker.get_baggage_tag(tag.tag_id)
        self.assertEqual(updated_tag.status, "MISSING")
        
        # Report the baggage as found
        found_event = self.tracker.report_found_baggage(
            tag_id=tag.tag_id,
            location="DEN_STORAGE",
            details={"found_by": "Staff", "location_details": "Storage room B"}
        )
        
        # Verify the found event
        self.assertEqual(found_event.event_type, BaggageEventType.FOUND)
        self.assertEqual(found_event.location, "DEN_STORAGE")
        
        # Verify the tag status was updated
        updated_tag = self.tracker.get_baggage_tag(tag.tag_id)
        self.assertEqual(updated_tag.status, "FOUND")
    
    def test_search_baggage(self):
        # Create multiple tags
        tag1 = self.tracker.create_baggage_tag(
            passenger_name="John Smith",
            flight_number="AA123",
            origin="JFK",
            destination="LAX"
        )
        
        tag2 = self.tracker.create_baggage_tag(
            passenger_name="John Doe",
            flight_number="AA123",
            origin="JFK",
            destination="SFO"
        )
        
        tag3 = self.tracker.create_baggage_tag(
            passenger_name="Jane Doe",
            flight_number="UA456",
            origin="ORD",
            destination="LAX"
        )
        
        # Search by passenger name
        results = self.tracker.search_baggage(passenger_name="John")
        self.assertEqual(len(results), 2)
        self.assertIn(tag1, results)
        self.assertIn(tag2, results)
        
        # Search by flight number
        results = self.tracker.search_baggage(flight_number="AA123")
        self.assertEqual(len(results), 2)
        self.assertIn(tag1, results)
        self.assertIn(tag2, results)
        
        # Search by destination
        results = self.tracker.search_baggage(destination="LAX")
        self.assertEqual(len(results), 2)
        self.assertIn(tag1, results)
        self.assertIn(tag3, results)
        
        # Search by multiple criteria
        results = self.tracker.search_baggage(passenger_name="John", destination="LAX")
        self.assertEqual(len(results), 1)
        self.assertIn(tag1, results)
    
    def test_equipment_registration_and_status(self):
        # Create and register equipment
        scanner1 = BaggageScanner(location="CHECK_IN_COUNTER")
        scanner2 = BaggageScanner(location="SECURITY_CHECKPOINT")
        sorter = BaggageSorter(location="SORTING_FACILITY")
        carousel = BaggageCarousel(location="ARRIVALS", carousel_number=3)
        
        self.tracker.register_scanner(scanner1)
        self.tracker.register_scanner(scanner2)
        self.tracker.register_sorter(sorter)
        self.tracker.register_carousel(carousel)
        
        # Get equipment status
        status = self.tracker.get_equipment_status()
        
        # Verify scanners
        self.assertEqual(len(status["scanners"]), 2)
        self.assertIn(scanner1.scanner_id, status["scanners"])
        self.assertIn(scanner2.scanner_id, status["scanners"])
        self.assertEqual(status["scanners"][scanner1.scanner_id]["location"], "CHECK_IN_COUNTER")
        self.assertEqual(status["scanners"][scanner2.scanner_id]["location"], "SECURITY_CHECKPOINT")
        
        # Verify sorter
        self.assertEqual(len(status["sorters"]), 1)
        self.assertIn(sorter.sorter_id, status["sorters"])
        self.assertEqual(status["sorters"][sorter.sorter_id]["location"], "SORTING_FACILITY")
        
        # Verify carousel
        self.assertEqual(len(status["carousels"]), 1)
        self.assertIn(carousel.carousel_id, status["carousels"])
        self.assertEqual(status["carousels"][carousel.carousel_id]["location"], "ARRIVALS")
        self.assertEqual(status["carousels"][carousel.carousel_id]["number"], 3)
    
    def test_save_and_load_data(self):
        # Create some data
        tag = self.tracker.create_baggage_tag(
            passenger_name="Test User",
            flight_number="TEST123",
            origin="TEST",
            destination="DEST"
        )
        
        # Save the data
        self.tracker.save()
        
        # Create a new tracker instance that should load the saved data
        new_tracker = BaggageTracker(data_directory=self.test_data_dir)
        
        # Verify the data was loaded
        self.assertIn(tag.tag_id, new_tracker.tags)
        loaded_tag = new_tracker.get_baggage_tag(tag.tag_id)
        self.assertEqual(loaded_tag.passenger_name, "Test User")
        self.assertEqual(loaded_tag.flight_number, "TEST123")
        
        # Verify the events were loaded
        self.assertIn(tag.tag_id, new_tracker.tag_events)
        self.assertEqual(len(new_tracker.tag_events[tag.tag_id]), 1)  # CHECK_IN event


if __name__ == "__main__":
    unittest.main()