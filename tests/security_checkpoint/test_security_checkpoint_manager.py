import unittest
import os
import shutil
import tempfile
from datetime import datetime, timedelta

from src.security_checkpoint.security_checkpoint_manager import SecurityCheckpointManager
from src.security_checkpoint.checkpoint import CheckpointStatus
from src.security_checkpoint.security_lane import LaneStatus, LaneType
from src.security_checkpoint.security_officer import OfficerRole, OfficerStatus
from src.security_checkpoint.security_equipment import EquipmentType, EquipmentStatus
from src.security_checkpoint.security_event import (
    SecurityEventType, ScreeningType, ScreeningResult, BaggageScreeningResult
)


class TestSecurityCheckpointManager(unittest.TestCase):
    """Test cases for the SecurityCheckpointManager class."""
    
    def setUp(self):
        """Set up test environment before each test."""
        # Create a temporary directory for test data
        self.test_data_dir = tempfile.mkdtemp()
        self.manager = SecurityCheckpointManager(data_dir=self.test_data_dir)
        
        # Create test data
        self._create_test_data()
    
    def tearDown(self):
        """Clean up test environment after each test."""
        # Remove the temporary directory
        shutil.rmtree(self.test_data_dir)
    
    def _create_test_data(self):
        """Create test data for use in tests."""
        # Create checkpoints
        self.checkpoint1 = self.manager.create_checkpoint(
            location="Terminal A Main", terminal="A", status=CheckpointStatus.OPEN
        )
        self.checkpoint2 = self.manager.create_checkpoint(
            location="Terminal B Main", terminal="B", status=CheckpointStatus.OPEN
        )
        
        # Create lanes
        self.lane1 = self.manager.create_lane(
            checkpoint_id=self.checkpoint1.checkpoint_id, lane_number="A1", lane_type=LaneType.STANDARD
        )
        self.lane2 = self.manager.create_lane(
            checkpoint_id=self.checkpoint1.checkpoint_id, lane_number="A2", lane_type=LaneType.PRIORITY
        )
        self.lane3 = self.manager.create_lane(
            checkpoint_id=self.checkpoint2.checkpoint_id, lane_number="B1", lane_type=LaneType.STANDARD
        )
        
        # Create officers
        self.officer1 = self.manager.register_officer(
            first_name="John", last_name="Doe", badge_number="12345", role=OfficerRole.SCREENER
        )
        self.officer2 = self.manager.register_officer(
            first_name="Jane", last_name="Smith", badge_number="67890", role=OfficerRole.SUPERVISOR
        )
        
        # Create equipment
        self.equipment1 = self.manager.register_equipment(
            equipment_type=EquipmentType.X_RAY, model="XR-2000", 
            serial_number="XR2000-123", manufacturer="Security Systems Inc."
        )
        self.equipment2 = self.manager.register_equipment(
            equipment_type=EquipmentType.BODY_SCANNER, model="BS-1000", 
            serial_number="BS1000-456", manufacturer="Security Systems Inc."
        )
    
    def test_checkpoint_creation_and_retrieval(self):
        """Test creating and retrieving checkpoints."""
        # Test checkpoint creation
        checkpoint = self.manager.create_checkpoint(
            location="Terminal C Main", terminal="C", status=CheckpointStatus.CLOSED
        )
        self.assertIsNotNone(checkpoint)
        self.assertEqual(checkpoint.location, "Terminal C Main")
        self.assertEqual(checkpoint.terminal, "C")
        self.assertEqual(checkpoint.status, CheckpointStatus.CLOSED)
        
        # Test checkpoint retrieval by ID
        retrieved = self.manager.get_checkpoint(checkpoint.checkpoint_id)
        self.assertEqual(retrieved, checkpoint)
        
        # Test checkpoint retrieval by terminal
        checkpoints = self.manager.get_checkpoints_by_terminal("C")
        self.assertEqual(len(checkpoints), 1)
        self.assertEqual(checkpoints[0], checkpoint)
        
        # Test checkpoint retrieval by status
        checkpoints = self.manager.get_checkpoints_by_status(CheckpointStatus.CLOSED)
        self.assertIn(checkpoint, checkpoints)
    
    def test_lane_creation_and_retrieval(self):
        """Test creating and retrieving security lanes."""
        # Test lane creation
        lane = self.manager.create_lane(
            checkpoint_id=self.checkpoint1.checkpoint_id, lane_number="A3", lane_type=LaneType.EMPLOYEE
        )
        self.assertIsNotNone(lane)
        self.assertEqual(lane.lane_number, "A3")
        self.assertEqual(lane.checkpoint_id, self.checkpoint1.checkpoint_id)
        self.assertEqual(lane.lane_type, LaneType.EMPLOYEE)
        
        # Test lane retrieval by ID
        retrieved = self.manager.get_lane(lane.lane_id)
        self.assertEqual(retrieved, lane)
        
        # Test lane retrieval by checkpoint
        lanes = self.manager.get_lanes_by_checkpoint(self.checkpoint1.checkpoint_id)
        self.assertIn(lane, lanes)
        self.assertEqual(len(lanes), 3)  # lane1, lane2, and the new lane
        
        # Test lane retrieval by type
        lanes = self.manager.get_lanes_by_type(LaneType.EMPLOYEE)
        self.assertIn(lane, lanes)
        self.assertEqual(len(lanes), 1)
    
    def test_officer_registration_and_retrieval(self):
        """Test registering and retrieving security officers."""
        # Test officer registration
        officer = self.manager.register_officer(
            first_name="Robert", last_name="Johnson", badge_number="24680", role=OfficerRole.MANAGER
        )
        self.assertIsNotNone(officer)
        self.assertEqual(officer.first_name, "Robert")
        self.assertEqual(officer.last_name, "Johnson")
        self.assertEqual(officer.badge_number, "24680")
        self.assertEqual(officer.role, OfficerRole.MANAGER)
        
        # Test officer retrieval by ID
        retrieved = self.manager.get_officer(officer.officer_id)
        self.assertEqual(retrieved, officer)
        
        # Test officer retrieval by badge
        retrieved = self.manager.get_officer_by_badge("24680")
        self.assertEqual(retrieved, officer)
        
        # Test officer retrieval by role
        officers = self.manager.get_officers_by_role(OfficerRole.MANAGER)
        self.assertIn(officer, officers)
        self.assertEqual(len(officers), 1)
    
    def test_equipment_registration_and_retrieval(self):
        """Test registering and retrieving security equipment."""
        # Test equipment registration
        equipment = self.manager.register_equipment(
            equipment_type=EquipmentType.METAL_DETECTOR, model="MD-500", 
            serial_number="MD500-789", manufacturer="Security Devices Co."
        )
        self.assertIsNotNone(equipment)
        self.assertEqual(equipment.equipment_type, EquipmentType.METAL_DETECTOR)
        self.assertEqual(equipment.model, "MD-500")
        self.assertEqual(equipment.serial_number, "MD500-789")
        self.assertEqual(equipment.manufacturer, "Security Devices Co.")
        
        # Test equipment retrieval by ID
        retrieved = self.manager.get_equipment(equipment.equipment_id)
        self.assertEqual(retrieved, equipment)
        
        # Test equipment retrieval by serial
        retrieved = self.manager.get_equipment_by_serial("MD500-789")
        self.assertEqual(retrieved, equipment)
        
        # Test equipment retrieval by type
        equipment_list = self.manager.get_equipment_by_type(EquipmentType.METAL_DETECTOR)
        self.assertIn(equipment, equipment_list)
        self.assertEqual(len(equipment_list), 1)
    
    def test_checkpoint_status_update(self):
        """Test updating checkpoint status."""
        # Update checkpoint status
        result = self.manager.update_checkpoint_status(
            self.checkpoint1.checkpoint_id, CheckpointStatus.MAINTENANCE, "Scheduled maintenance"
        )
        self.assertTrue(result)
        
        # Verify status was updated
        checkpoint = self.manager.get_checkpoint(self.checkpoint1.checkpoint_id)
        self.assertEqual(checkpoint.status, CheckpointStatus.MAINTENANCE)
        
        # Test retrieving checkpoints by updated status
        checkpoints = self.manager.get_checkpoints_by_status(CheckpointStatus.MAINTENANCE)
        self.assertIn(checkpoint, checkpoints)
    
    def test_lane_status_update(self):
        """Test updating lane status."""
        # Update lane status
        result = self.manager.update_lane_status(
            self.lane1.lane_id, LaneStatus.MAINTENANCE, "Equipment repair"
        )
        self.assertTrue(result)
        
        # Verify status was updated
        lane = self.manager.get_lane(self.lane1.lane_id)
        self.assertEqual(lane.status, LaneStatus.MAINTENANCE)
        
        # Test retrieving lanes by updated status
        lanes = self.manager.get_lanes_by_status(LaneStatus.MAINTENANCE)
        self.assertIn(lane, lanes)
    
    def test_officer_status_update(self):
        """Test updating officer status."""
        # Update officer status
        result = self.manager.update_officer_status(
            self.officer1.officer_id, OfficerStatus.ON_DUTY, "Started shift"
        )
        self.assertTrue(result)
        
        # Verify status was updated
        officer = self.manager.get_officer(self.officer1.officer_id)
        self.assertEqual(officer.status, OfficerStatus.ON_DUTY)
        
        # Test retrieving officers by updated status
        officers = self.manager.get_officers_by_status(OfficerStatus.ON_DUTY)
        self.assertIn(officer, officers)
    
    def test_equipment_status_update(self):
        """Test updating equipment status."""
        # Update equipment status
        result = self.manager.update_equipment_status(
            self.equipment1.equipment_id, EquipmentStatus.MAINTENANCE, "Scheduled calibration"
        )
        self.assertTrue(result)
        
        # Verify status was updated
        equipment = self.manager.get_equipment(self.equipment1.equipment_id)
        self.assertEqual(equipment.status, EquipmentStatus.MAINTENANCE)
        
        # Test retrieving equipment by updated status
        equipment_list = self.manager.get_equipment_by_status(EquipmentStatus.MAINTENANCE)
        self.assertIn(equipment, equipment_list)
    
    def test_lane_open_close(self):
        """Test opening and closing security lanes."""
        # Close a lane
        result = self.manager.close_lane(self.lane1.lane_id, "End of shift")
        self.assertTrue(result)
        
        # Verify lane is closed
        lane = self.manager.get_lane(self.lane1.lane_id)
        self.assertEqual(lane.status, LaneStatus.CLOSED)
        
        # Open the lane
        result = self.manager.open_lane(self.lane1.lane_id, "Start of shift")
        self.assertTrue(result)
        
        # Verify lane is open
        lane = self.manager.get_lane(self.lane1.lane_id)
        self.assertEqual(lane.status, LaneStatus.OPEN)
    
    def test_officer_assignment(self):
        """Test assigning officers to checkpoints and lanes."""
        # Assign officer to checkpoint
        result = self.manager.assign_officer_to_checkpoint(
            self.officer1.officer_id, self.checkpoint1.checkpoint_id
        )
        self.assertTrue(result)
        
        # Verify officer is assigned to checkpoint
        officer = self.manager.get_officer(self.officer1.officer_id)
        self.assertEqual(officer.assigned_checkpoint, self.checkpoint1.checkpoint_id)
        
        # Test retrieving officers by checkpoint
        officers = self.manager.get_officers_by_checkpoint(self.checkpoint1.checkpoint_id)
        self.assertIn(officer, officers)
        
        # Assign officer to lane
        result = self.manager.assign_officer_to_lane(
            self.officer1.officer_id, self.lane1.lane_id
        )
        self.assertTrue(result)
        
        # Verify officer is assigned to lane
        officer = self.manager.get_officer(self.officer1.officer_id)
        self.assertEqual(officer.assigned_lane, self.lane1.lane_id)
        
        # Test retrieving officers by lane
        officers = self.manager.get_officers_by_lane(self.lane1.lane_id)
        self.assertIn(officer, officers)
    
    def test_equipment_assignment(self):
        """Test assigning equipment to checkpoints and lanes."""
        # Assign equipment to checkpoint
        result = self.manager.assign_equipment_to_checkpoint(
            self.equipment1.equipment_id, self.checkpoint1.checkpoint_id
        )
        self.assertTrue(result)
        
        # Verify equipment is assigned to checkpoint
        equipment = self.manager.get_equipment(self.equipment1.equipment_id)
        self.assertEqual(equipment.checkpoint_id, self.checkpoint1.checkpoint_id)
        
        # Test retrieving equipment by checkpoint
        equipment_list = self.manager.get_equipment_by_checkpoint(self.checkpoint1.checkpoint_id)
        self.assertIn(equipment, equipment_list)
        
        # Assign equipment to lane
        result = self.manager.assign_equipment_to_lane(
            self.equipment1.equipment_id, self.lane1.lane_id
        )
        self.assertTrue(result)
        
        # Verify equipment is assigned to lane
        equipment = self.manager.get_equipment(self.equipment1.equipment_id)
        self.assertEqual(equipment.lane_id, self.lane1.lane_id)
        
        # Test retrieving equipment by lane
        equipment_list = self.manager.get_equipment_by_lane(self.lane1.lane_id)
        self.assertIn(equipment, equipment_list)
    
    def test_security_event_creation_and_retrieval(self):
        """Test creating and retrieving security events."""
        # Create security event
        event = self.manager.create_security_event(
            event_type=SecurityEventType.PROHIBITED_ITEM,
            checkpoint_id=self.checkpoint1.checkpoint_id,
            lane_id=self.lane1.lane_id,
            severity="medium"
        )
        self.assertIsNotNone(event)
        self.assertEqual(event.event_type, SecurityEventType.PROHIBITED_ITEM)
        self.assertEqual(event.checkpoint_id, self.checkpoint1.checkpoint_id)
        self.assertEqual(event.lane_id, self.lane1.lane_id)
        self.assertEqual(event.severity, "medium")
        
        # Test event retrieval by ID
        retrieved = self.manager.get_security_event(event.event_id)
        self.assertEqual(retrieved, event)
        
        # Test event retrieval by type
        events = self.manager.get_security_events_by_type(SecurityEventType.PROHIBITED_ITEM)
        self.assertIn(event, events)
        
        # Test event retrieval by checkpoint
        events = self.manager.get_security_events_by_checkpoint(self.checkpoint1.checkpoint_id)
        self.assertIn(event, events)
        
        # Test event retrieval by severity
        events = self.manager.get_security_events_by_severity("medium")
        self.assertIn(event, events)
    
    def test_security_event_status_update(self):
        """Test updating security event status."""
        # Create security event
        event = self.manager.create_security_event(
            event_type=SecurityEventType.SUSPICIOUS_BEHAVIOR,
            checkpoint_id=self.checkpoint1.checkpoint_id
        )
        
        # Update event status
        result = self.manager.update_security_event_status(
            event.event_id, "in_progress", "Officer investigating"
        )
        self.assertTrue(result)
        
        # Verify status was updated
        event = self.manager.get_security_event(event.event_id)
        self.assertEqual(event.status, "in_progress")
        
        # Test retrieving events by updated status
        events = self.manager.get_security_events_by_status("in_progress")
        self.assertIn(event, events)
        
        # Resolve the event
        result = self.manager.resolve_security_event(
            event.event_id, "False alarm, passenger cleared"
        )
        self.assertTrue(result)
        
        # Verify event is resolved
        event = self.manager.get_security_event(event.event_id)
        self.assertEqual(event.status, "resolved")
    
    def test_passenger_screening(self):
        """Test passenger screening functionality."""
        # Create passenger screening
        screening = self.manager.create_passenger_screening(
            passenger_id="P12345",
            checkpoint_id=self.checkpoint1.checkpoint_id,
            lane_id=self.lane1.lane_id,
            screening_type=ScreeningType.STANDARD
        )
        self.assertIsNotNone(screening)
        self.assertEqual(screening.passenger_id, "P12345")
        self.assertEqual(screening.checkpoint_id, self.checkpoint1.checkpoint_id)
        self.assertEqual(screening.lane_id, self.lane1.lane_id)
        self.assertEqual(screening.screening_type, ScreeningType.STANDARD)
        
        # Test screening retrieval by ID
        retrieved = self.manager.get_passenger_screening(screening.screening_id)
        self.assertEqual(retrieved, screening)
        
        # Test screening retrieval by passenger
        screenings = self.manager.get_passenger_screenings_by_passenger("P12345")
        self.assertIn(screening, screenings)
        
        # Complete the screening
        result = self.manager.complete_passenger_screening(
            screening.screening_id, ScreeningResult.CLEAR, 45.0
        )
        self.assertTrue(result)
        
        # Verify screening is completed
        screening = self.manager.get_passenger_screening(screening.screening_id)
        self.assertEqual(screening.result, ScreeningResult.CLEAR)
        self.assertEqual(screening.duration, 45.0)
        self.assertTrue(screening.completed)
        
        # Test screening retrieval by result
        screenings = self.manager.get_passenger_screenings_by_result(ScreeningResult.CLEAR)
        self.assertIn(screening, screenings)
    
    def test_baggage_screening(self):
        """Test baggage screening functionality."""
        # Create baggage screening
        screening = self.manager.create_baggage_screening(
            baggage_id="B67890",
            checkpoint_id=self.checkpoint1.checkpoint_id,
            passenger_id="P12345",
            lane_id=self.lane1.lane_id
        )
        self.assertIsNotNone(screening)
        self.assertEqual(screening.baggage_id, "B67890")
        self.assertEqual(screening.checkpoint_id, self.checkpoint1.checkpoint_id)
        self.assertEqual(screening.passenger_id, "P12345")
        self.assertEqual(screening.lane_id, self.lane1.lane_id)
        
        # Test screening retrieval by ID
        retrieved = self.manager.get_baggage_screening(screening.screening_id)
        self.assertEqual(retrieved, screening)
        
        # Test screening retrieval by baggage
        screenings = self.manager.get_baggage_screenings_by_baggage("B67890")
        self.assertIn(screening, screenings)
        
        # Test screening retrieval by passenger
        screenings = self.manager.get_baggage_screenings_by_passenger("P12345")
        self.assertIn(screening, screenings)
        
        # Complete the screening
        result = self.manager.complete_baggage_screening(
            screening.screening_id, BaggageScreeningResult.CLEAR, 30.0
        )
        self.assertTrue(result)
        
        # Verify screening is completed
        screening = self.manager.get_baggage_screening(screening.screening_id)
        self.assertEqual(screening.result, BaggageScreeningResult.CLEAR)
        self.assertEqual(screening.duration, 30.0)
        self.assertTrue(screening.completed)
        
        # Test screening retrieval by result
        screenings = self.manager.get_baggage_screenings_by_result(BaggageScreeningResult.CLEAR)
        self.assertIn(screening, screenings)
    
    def test_prohibited_item_recording(self):
        """Test recording prohibited items."""
        # Create passenger screening
        passenger_screening = self.manager.create_passenger_screening(
            passenger_id="P12345",
            checkpoint_id=self.checkpoint1.checkpoint_id,
            lane_id=self.lane1.lane_id
        )
        
        # Record prohibited item for passenger
        result = self.manager.record_prohibited_item(
            passenger_screening.screening_id,
            "Knife",
            "Small pocket knife",
            "Confiscated"
        )
        self.assertTrue(result)
        
        # Verify prohibited item was recorded
        screening = self.manager.get_passenger_screening(passenger_screening.screening_id)
        self.assertEqual(len(screening.prohibited_items), 1)
        self.assertEqual(screening.prohibited_items[0]["item_type"], "Knife")
        
        # Create baggage screening
        baggage_screening = self.manager.create_baggage_screening(
            baggage_id="B67890",
            checkpoint_id=self.checkpoint1.checkpoint_id,
            passenger_id="P12345"
        )
        
        # Record prohibited item for baggage
        result = self.manager.record_baggage_prohibited_item(
            baggage_screening.screening_id,
            "Liquid",
            "350ml bottle of water",
            "Disposed"
        )
        self.assertTrue(result)
        
        # Verify prohibited item was recorded
        screening = self.manager.get_baggage_screening(baggage_screening.screening_id)
        self.assertEqual(len(screening.prohibited_items), 1)
        self.assertEqual(screening.prohibited_items[0]["item_type"], "Liquid")
        
        # Check that security events were created for both prohibited items
        events = self.manager.get_security_events_by_type(SecurityEventType.PROHIBITED_ITEM)
        self.assertEqual(len(events), 2)
    
    def test_wait_time_management(self):
        """Test wait time recording and retrieval."""
        # Record wait times for checkpoint
        self.manager.record_wait_time(self.checkpoint1.checkpoint_id, 10.0)
        self.manager.record_wait_time(self.checkpoint1.checkpoint_id, 15.0)
        self.manager.record_wait_time(self.checkpoint1.checkpoint_id, 12.0)
        
        # Get average wait time for checkpoint
        avg_wait = self.manager.get_average_wait_time(self.checkpoint1.checkpoint_id)
        self.assertAlmostEqual(avg_wait, (10.0 + 15.0 + 12.0) / 3, places=1)
        
        # Get system-wide average wait time
        system_avg = self.manager.get_average_wait_time()
        self.assertAlmostEqual(system_avg, (10.0 + 15.0 + 12.0) / 3, places=1)
    
    def test_queue_management(self):
        """Test queue length management."""
        # Update queue lengths for lanes
        self.manager.update_queue_length(self.lane1.lane_id, 15)
        self.manager.update_queue_length(self.lane2.lane_id, 8)
        
        # Verify queue lengths were updated
        lane1 = self.manager.get_lane(self.lane1.lane_id)
        self.assertEqual(lane1.current_queue_length, 15)
        
        lane2 = self.manager.get_lane(self.lane2.lane_id)
        self.assertEqual(lane2.current_queue_length, 8)
        
        # Get total queue length for checkpoint
        total_queue = self.manager.get_total_queue_length(self.checkpoint1.checkpoint_id)
        self.assertEqual(total_queue, 23)  # 15 + 8
    
    def test_system_stats(self):
        """Test system statistics."""
        # Create and complete some screenings to generate stats
        passenger_screening = self.manager.create_passenger_screening(
            passenger_id="P12345",
            checkpoint_id=self.checkpoint1.checkpoint_id
        )
        self.manager.complete_passenger_screening(
            passenger_screening.screening_id, ScreeningResult.CLEAR, 45.0
        )
        
        baggage_screening = self.manager.create_baggage_screening(
            baggage_id="B67890",
            checkpoint_id=self.checkpoint1.checkpoint_id
        )
        self.manager.complete_baggage_screening(
            baggage_screening.screening_id, BaggageScreeningResult.CLEAR, 30.0
        )
        
        # Record wait time
        self.manager.record_wait_time(self.checkpoint1.checkpoint_id, 12.0)
        
        # Get system stats
        stats = self.manager.get_system_stats()
        
        # Verify stats
        self.assertEqual(stats["passengers_processed_today"], 1)
        self.assertEqual(stats["baggage_processed_today"], 1)
        self.assertAlmostEqual(stats["average_wait_time"], 12.0)
    
    def test_checkpoint_stats(self):
        """Test checkpoint statistics."""
        # Set up checkpoint with officers and equipment
        self.manager.assign_officer_to_checkpoint(
            self.officer1.officer_id, self.checkpoint1.checkpoint_id
        )
        self.manager.update_officer_status(
            self.officer1.officer_id, OfficerStatus.ON_DUTY
        )
        
        self.manager.assign_equipment_to_checkpoint(
            self.equipment1.equipment_id, self.checkpoint1.checkpoint_id
        )
        
        # Open lanes
        self.manager.open_lane(self.lane1.lane_id)
        
        # Get checkpoint stats
        stats = self.manager.get_checkpoint_stats(self.checkpoint1.checkpoint_id)
        
        # Verify stats
        self.assertEqual(stats["checkpoint_id"], self.checkpoint1.checkpoint_id)
        self.assertEqual(stats["status"], CheckpointStatus.OPEN.value)
        self.assertEqual(stats["open_lanes"], 1)
        self.assertEqual(stats["total_lanes"], 2)  # lane1 and lane2
        self.assertEqual(stats["officers_on_duty"], 1)
        self.assertEqual(stats["total_officers"], 1)
        self.assertEqual(stats["operational_equipment"], 1)
    
    def test_daily_stats_reset(self):
        """Test resetting daily statistics."""
        # Create and complete some screenings to generate stats
        passenger_screening = self.manager.create_passenger_screening(
            passenger_id="P12345",
            checkpoint_id=self.checkpoint1.checkpoint_id
        )
        self.manager.complete_passenger_screening(
            passenger_screening.screening_id, ScreeningResult.CLEAR, 45.0
        )
        
        baggage_screening = self.manager.create_baggage_screening(
            baggage_id="B67890",
            checkpoint_id=self.checkpoint1.checkpoint_id
        )
        self.manager.complete_baggage_screening(
            baggage_screening.screening_id, BaggageScreeningResult.CLEAR, 30.0
        )
        
        # Get current stats
        stats_before = self.manager.get_system_stats()
        self.assertEqual(stats_before["passengers_processed_today"], 1)
        self.assertEqual(stats_before["baggage_processed_today"], 1)
        
        # Reset daily stats
        self.manager.reset_daily_stats()
        
        # Get stats after reset
        stats_after = self.manager.get_system_stats()
        self.assertEqual(stats_after["passengers_processed_today"], 0)
        self.assertEqual(stats_after["baggage_processed_today"], 0)
        
        # Check that daily stats were saved
        today = datetime.now().strftime("%Y-%m-%d")
        daily_stats = self.manager.get_daily_stats(today)
        self.assertEqual(daily_stats["passengers_processed"], 1)
        self.assertEqual(daily_stats["baggage_processed"], 1)
    
    def test_data_persistence(self):
        """Test saving and loading data."""
        # Create additional test data
        checkpoint = self.manager.create_checkpoint(
            location="Terminal C Main", terminal="C", status=CheckpointStatus.OPEN
        )
        lane = self.manager.create_lane(
            checkpoint_id=checkpoint.checkpoint_id, lane_number="C1"
        )
        officer = self.manager.register_officer(
            first_name="Michael", last_name="Brown", badge_number="13579"
        )
        equipment = self.manager.register_equipment(
            equipment_type=EquipmentType.EXPLOSIVE_DETECTOR, model="ED-100", 
            serial_number="ED100-123", manufacturer="Security Tech"
        )
        
        # Save data
        result = self.manager.save_data()
        self.assertTrue(result)
        
        # Create a new manager instance and load data
        new_manager = SecurityCheckpointManager(data_dir=self.test_data_dir)
        result = new_manager.load_data()
        self.assertTrue(result)
        
        # Verify data was loaded correctly
        self.assertEqual(len(new_manager.checkpoints), len(self.manager.checkpoints))
        self.assertEqual(len(new_manager.lanes), len(self.manager.lanes))
        self.assertEqual(len(new_manager.officers), len(self.manager.officers))
        self.assertEqual(len(new_manager.equipment), len(self.manager.equipment))
        
        # Verify specific objects were loaded
        loaded_checkpoint = new_manager.get_checkpoint(checkpoint.checkpoint_id)
        self.assertIsNotNone(loaded_checkpoint)
        self.assertEqual(loaded_checkpoint.location, checkpoint.location)
        
        loaded_lane = new_manager.get_lane(lane.lane_id)
        self.assertIsNotNone(loaded_lane)
        self.assertEqual(loaded_lane.lane_number, lane.lane_number)
        
        loaded_officer = new_manager.get_officer(officer.officer_id)
        self.assertIsNotNone(loaded_officer)
        self.assertEqual(loaded_officer.badge_number, officer.badge_number)
        
        loaded_equipment = new_manager.get_equipment(equipment.equipment_id)
        self.assertIsNotNone(loaded_equipment)
        self.assertEqual(loaded_equipment.serial_number, equipment.serial_number)


if __name__ == "__main__":
    unittest.main()