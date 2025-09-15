import unittest
from unittest.mock import MagicMock, patch
import sys
import os
from datetime import datetime

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.passenger_interface.interface_manager import PassengerInterfaceManager
from src.passenger_interface.events import Event, EventType
from src.passenger_interface.exceptions import ValidationError


class TestPassengerInterfaceManager(unittest.TestCase):
    """Test cases for the PassengerInterfaceManager class."""
    
    def setUp(self):
        """Set up test fixtures before each test method."""
        # Create mock objects for dependencies
        self.mock_display_system = MagicMock()
        self.mock_mobile_app = MagicMock()
        self.mock_kiosk = MagicMock()
        self.mock_notification_system = MagicMock()
        self.mock_config = MagicMock()
        self.mock_validator = MagicMock()
        self.mock_event_bus = MagicMock()
        
        # Create a PassengerInterfaceManager instance with mock dependencies
        with patch('src.passenger_interface.interface_manager.PassengerDisplaySystem', return_value=self.mock_display_system), \
             patch('src.passenger_interface.interface_manager.PassengerMobileApp', return_value=self.mock_mobile_app), \
             patch('src.passenger_interface.interface_manager.PassengerKiosk', return_value=self.mock_kiosk), \
             patch('src.passenger_interface.interface_manager.PassengerNotificationSystem', return_value=self.mock_notification_system), \
             patch('src.passenger_interface.interface_manager.PassengerInterfaceConfig', return_value=self.mock_config), \
             patch('src.passenger_interface.interface_manager.DataValidator', return_value=self.mock_validator), \
             patch('src.passenger_interface.interface_manager.EventBus', return_value=self.mock_event_bus):
            self.manager = PassengerInterfaceManager()
    
    def test_update_flight_information_success(self):
        """Test successful flight information update."""
        # Prepare test data
        flight_data = [
            {
                "flight_number": "AA123",
                "status": "On Time",
                "departure_time": "2023-06-15T14:30:00",
                "arrival_time": "2023-06-15T16:45:00",
                "gate": "B12",
                "status_change": True
            }
        ]
        
        # Call the method under test
        result = self.manager.update_flight_information(flight_data)
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify that the validator was called
        self.mock_validator.validate_required.assert_called()
        self.mock_validator.validate_flight_number.assert_called()
        
        # Verify that the event was published
        self.mock_event_bus.publish.assert_called_once()
        
        # Verify that the display system was updated
        self.mock_display_system.update_flight_information.assert_called_once_with(flight_data)
        
        # Verify that notifications were sent
        self.mock_notification_system.send_flight_update.assert_called_once()
    
    def test_update_flight_information_validation_error(self):
        """Test flight information update with validation error."""
        # Prepare test data with invalid flight number
        flight_data = [
            {
                "flight_number": "invalid",  # Invalid flight number
                "status": "On Time",
                "departure_time": "2023-06-15T14:30:00"
            }
        ]
        
        # Configure the mock validator to raise a ValidationError
        self.mock_validator.validate_flight_number.side_effect = ValidationError("Invalid flight number", "flight_number")
        
        # Call the method under test and verify that it raises a ValidationError
        with self.assertRaises(ValidationError):
            self.manager.update_flight_information(flight_data)
        
        # Verify that the event was not published
        self.mock_event_bus.publish.assert_not_called()
        
        # Verify that the display system was not updated
        self.mock_display_system.update_flight_information.assert_not_called()
    
    def test_update_baggage_information_success(self):
        """Test successful baggage information update."""
        # Prepare test data
        baggage_data = [
            {
                "bag_tag": "BA123456",
                "passenger_name": "John Doe",
                "status": "Arrived",
                "location": "Carousel 5",
                "carousel": "5",
                "status_change": True
            }
        ]
        
        # Call the method under test
        result = self.manager.update_baggage_information(baggage_data)
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify that the validator was called
        self.mock_validator.validate_required.assert_called()
        self.mock_validator.validate_bag_tag.assert_called()
        
        # Verify that the event was published
        self.mock_event_bus.publish.assert_called_once()
        
        # Verify that the display system was updated
        self.mock_display_system.update_baggage_information.assert_called_once_with(baggage_data)
        
        # Verify that notifications were sent
        self.mock_notification_system.send_baggage_update.assert_called_once()
    
    def test_handle_gate_change_success(self):
        """Test successful gate change handling."""
        # Call the method under test
        result = self.manager.handle_gate_change("AA123", "C15", "2023-06-15T15:30:00")
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify that the validator was called
        self.mock_validator.validate_flight_number.assert_called_once_with("AA123")
        self.mock_validator.validate_string.assert_called()
        self.mock_validator.validate_datetime.assert_called_once()
        
        # Verify that the event was published
        self.mock_event_bus.publish.assert_called_once()
        
        # Verify that the display system was updated
        self.mock_display_system.update_flight_information.assert_called_once()
        
        # Verify that notifications were sent
        self.mock_notification_system.send_gate_change.assert_called_once()
    
    def test_handle_boarding_call_success(self):
        """Test successful boarding call handling."""
        # Call the method under test
        result = self.manager.handle_boarding_call("AA123", "C15", "Now Boarding", "Group 1")
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify that the validator was called
        self.mock_validator.validate_flight_number.assert_called_once_with("AA123")
        self.mock_validator.validate_string.assert_called()
        
        # Verify that the event was published
        self.mock_event_bus.publish.assert_called_once()
        
        # Verify that the display system was updated
        self.mock_display_system.update_flight_information.assert_called_once()
        
        # Verify that notifications were sent
        self.mock_notification_system.send_boarding_call.assert_called_once()
    
    def test_handle_emergency_situation_success(self):
        """Test successful emergency situation handling."""
        # Call the method under test
        result = self.manager.handle_emergency_situation("Weather alert: Severe thunderstorm warning", "high")
        
        # Verify the result
        self.assertTrue(result)
        
        # Verify that the validator was called
        self.mock_validator.validate_string.assert_called()
        
        # Verify that the event was published
        self.mock_event_bus.publish.assert_called_once()
        
        # Verify that the display system was updated
        self.mock_display_system.display_emergency_message.assert_called_once()
        
        # Verify that notifications were sent
        self.mock_notification_system.create_notification.assert_called_once()
    
    def test_get_interface_status(self):
        """Test getting interface status."""
        # Configure mock objects to return test data
        self.mock_display_system.displays = {"display1": {"status": "active", "type": "FLIGHT_INFO"}}
        self.mock_mobile_app.users = {"user1": {}}
        self.mock_mobile_app.sessions = {"session1": {"active": True}}
        self.mock_kiosk.kiosks = {"kiosk1": {"status": "active", "terminal": "Terminal A"}}
        self.mock_kiosk.sessions = {"session1": {"active": True}}
        self.mock_notification_system.subscribers = {"subscriber1": {}}
        self.mock_notification_system.notifications = [{"type": MagicMock(value="FLIGHT_UPDATE"), "channels": [MagicMock(value="MOBILE_PUSH")]}]
        self.mock_event_bus.subscribers = {"subscriber1": {}}
        
        # Call the method under test
        result = self.manager.get_interface_status()
        
        # Verify the result structure
        self.assertIn("timestamp", result)
        self.assertIn("display_system", result)
        self.assertIn("mobile_app", result)
        self.assertIn("kiosk", result)
        self.assertIn("notification_system", result)
        self.assertIn("event_system", result)


if __name__ == "__main__":
    unittest.main()