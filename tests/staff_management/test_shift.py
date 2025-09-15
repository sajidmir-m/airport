import unittest
from datetime import datetime, timedelta
from src.staff_management.shift import Shift, ShiftType


class TestShift(unittest.TestCase):
    """Test cases for the Shift class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.start_time = datetime.now().replace(hour=8, minute=0, second=0, microsecond=0)
        self.end_time = self.start_time + timedelta(hours=8)
        
        self.shift = Shift(
            shift_type=ShiftType.MORNING,
            start_time=self.start_time,
            end_time=self.end_time,
            department="SEC",
            location="Terminal 1"
        )

    def test_initialization(self):
        """Test shift initialization."""
        self.assertEqual(self.shift.shift_type, ShiftType.MORNING)
        self.assertEqual(self.shift.start_time, self.start_time)
        self.assertEqual(self.shift.end_time, self.end_time)
        self.assertEqual(self.shift.department, "SEC")
        self.assertEqual(self.shift.location, "Terminal 1")
        self.assertEqual(len(self.shift.assigned_staff), 0)
        self.assertEqual(self.shift.required_staff_count, 0)
        self.assertEqual(len(self.shift.required_roles), 0)
        self.assertEqual(len(self.shift.breaks), 0)
        self.assertEqual(len(self.shift.notes), 0)
        self.assertIsNotNone(self.shift.shift_id)  # Should generate a UUID

    def test_assign_remove_staff(self):
        """Test assigning and removing staff from shift."""
        # Assign staff
        self.shift.assign_staff("staff1")
        self.shift.assign_staff("staff2")
        self.assertEqual(len(self.shift.assigned_staff), 2)
        self.assertIn("staff1", self.shift.assigned_staff)
        self.assertIn("staff2", self.shift.assigned_staff)
        
        # Try to assign duplicate staff
        self.shift.assign_staff("staff1")
        self.assertEqual(len(self.shift.assigned_staff), 2)  # Should not add duplicate
        
        # Remove staff
        self.shift.remove_staff("staff1")
        self.assertEqual(len(self.shift.assigned_staff), 1)
        self.assertNotIn("staff1", self.shift.assigned_staff)
        self.assertIn("staff2", self.shift.assigned_staff)
        
        # Try to remove non-existent staff
        self.shift.remove_staff("staff3")
        self.assertEqual(len(self.shift.assigned_staff), 1)  # Should not change

    def test_set_required_staff(self):
        """Test setting required staff count and roles."""
        # Set required staff count
        self.shift.set_required_staff(5)
        self.assertEqual(self.shift.required_staff_count, 5)
        
        # Set required roles
        self.shift.set_required_roles(["SECURITY", "SUPERVISOR"])
        self.assertEqual(len(self.shift.required_roles), 2)
        self.assertIn("SECURITY", self.shift.required_roles)
        self.assertIn("SUPERVISOR", self.shift.required_roles)

    def test_update_status(self):
        """Test updating shift status."""
        self.assertEqual(self.shift.status, "scheduled")  # Default status
        
        # Update status
        self.shift.update_status("in_progress")
        self.assertEqual(self.shift.status, "in_progress")
        
        # Update status again
        self.shift.update_status("completed")
        self.assertEqual(self.shift.status, "completed")
        
        # Check status history
        self.assertEqual(len(self.shift.status_history), 2)
        self.assertEqual(self.shift.status_history[0]["status"], "in_progress")
        self.assertEqual(self.shift.status_history[1]["status"], "completed")

    def test_add_update_break(self):
        """Test adding and updating breaks."""
        # Add break
        break_start = self.start_time + timedelta(hours=2)
        break_end = break_start + timedelta(minutes=30)
        
        self.shift.add_break(
            break_type="Lunch",
            start_time=break_start,
            end_time=break_end
        )
        
        self.assertEqual(len(self.shift.breaks), 1)
        shift_break = self.shift.breaks[0]
        self.assertEqual(shift_break["break_type"], "Lunch")
        self.assertEqual(shift_break["start_time"], break_start)
        self.assertEqual(shift_break["end_time"], break_end)
        
        # Update break
        new_break_end = break_start + timedelta(minutes=45)
        self.shift.update_break(0, end_time=new_break_end)
        
        self.assertEqual(self.shift.breaks[0]["end_time"], new_break_end)
        
        # Add another break
        break_start2 = self.start_time + timedelta(hours=5)
        break_end2 = break_start2 + timedelta(minutes=15)
        
        self.shift.add_break(
            break_type="Coffee",
            start_time=break_start2,
            end_time=break_end2
        )
        
        self.assertEqual(len(self.shift.breaks), 2)
        self.assertEqual(self.shift.breaks[1]["break_type"], "Coffee")

    def test_add_note(self):
        """Test adding notes to shift."""
        # Add notes
        self.shift.add_note("Staff briefing at start of shift")
        self.shift.add_note("Special security procedures in effect")
        
        self.assertEqual(len(self.shift.notes), 2)
        self.assertEqual(self.shift.notes[0]["text"], "Staff briefing at start of shift")
        self.assertEqual(self.shift.notes[1]["text"], "Special security procedures in effect")
        
        # Check that notes contain timestamps
        for note in self.shift.notes:
            self.assertIn("timestamp", note)

    def test_calculate_duration(self):
        """Test calculating shift duration."""
        # 8-hour shift
        duration = self.shift.calculate_duration()
        self.assertEqual(duration.total_seconds(), 8 * 60 * 60)  # 8 hours in seconds
        
        # Create a different duration shift
        start_time = datetime.now().replace(hour=14, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=6)
        
        shift = Shift(
            shift_type=ShiftType.AFTERNOON,
            start_time=start_time,
            end_time=end_time,
            department="SEC"
        )
        
        duration = shift.calculate_duration()
        self.assertEqual(duration.total_seconds(), 6 * 60 * 60)  # 6 hours in seconds

    def test_check_staffing_level(self):
        """Test checking staffing level."""
        # Set required staff count
        self.shift.set_required_staff(3)
        
        # No staff assigned yet
        status = self.shift.check_staffing_level()
        self.assertEqual(status, "understaffed")
        
        # Assign some staff
        self.shift.assign_staff("staff1")
        status = self.shift.check_staffing_level()
        self.assertEqual(status, "understaffed")
        
        # Assign more staff to meet requirement
        self.shift.assign_staff("staff2")
        self.shift.assign_staff("staff3")
        status = self.shift.check_staffing_level()
        self.assertEqual(status, "adequate")
        
        # Assign extra staff
        self.shift.assign_staff("staff4")
        status = self.shift.check_staffing_level()
        self.assertEqual(status, "overstaffed")

    def test_to_dict(self):
        """Test converting shift to dictionary."""
        # Add some data to the shift
        self.shift.assign_staff("staff1")
        self.shift.assign_staff("staff2")
        self.shift.set_required_staff(3)
        self.shift.set_required_roles(["SECURITY", "SUPERVISOR"])
        self.shift.update_status("in_progress")
        
        break_start = self.start_time + timedelta(hours=2)
        break_end = break_start + timedelta(minutes=30)
        self.shift.add_break("Lunch", break_start, break_end)
        
        self.shift.add_note("Staff briefing at start of shift")
        
        # Convert to dictionary
        shift_dict = self.shift.to_dict()
        
        # Check dictionary contents
        self.assertEqual(shift_dict["shift_type"], ShiftType.MORNING.name)
        self.assertEqual(shift_dict["department"], "SEC")
        self.assertEqual(shift_dict["location"], "Terminal 1")
        self.assertEqual(len(shift_dict["assigned_staff"]), 2)
        self.assertEqual(shift_dict["required_staff_count"], 3)
        self.assertEqual(len(shift_dict["required_roles"]), 2)
        self.assertEqual(shift_dict["status"], "in_progress")
        self.assertEqual(len(shift_dict["breaks"]), 1)
        self.assertEqual(len(shift_dict["notes"]), 1)

    def test_from_dict(self):
        """Test creating shift from dictionary."""
        # Create a shift dictionary
        start_time = datetime.now().replace(hour=16, minute=0, second=0, microsecond=0)
        end_time = start_time + timedelta(hours=8)
        break_start = start_time + timedelta(hours=4)
        break_end = break_start + timedelta(minutes=30)
        
        shift_dict = {
            "shift_id": "12345678-1234-5678-1234-567812345678",
            "shift_type": "EVENING",
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "department": "OPS",
            "location": "Terminal 2",
            "assigned_staff": ["staff3", "staff4"],
            "required_staff_count": 2,
            "required_roles": ["GROUND_STAFF"],
            "status": "scheduled",
            "status_history": [
                {"status": "scheduled", "timestamp": datetime.now().isoformat()}
            ],
            "breaks": [
                {
                    "break_type": "Dinner",
                    "start_time": break_start.isoformat(),
                    "end_time": break_end.isoformat()
                }
            ],
            "notes": [
                {"text": "Evening briefing required", "timestamp": datetime.now().isoformat()}
            ]
        }
        
        # Create shift from dictionary
        shift = Shift.from_dict(shift_dict)
        
        # Check shift attributes
        self.assertEqual(shift.shift_id, "12345678-1234-5678-1234-567812345678")
        self.assertEqual(shift.shift_type, ShiftType.EVENING)
        self.assertEqual(shift.start_time.replace(microsecond=0), start_time)
        self.assertEqual(shift.end_time.replace(microsecond=0), end_time)
        self.assertEqual(shift.department, "OPS")
        self.assertEqual(shift.location, "Terminal 2")
        self.assertEqual(len(shift.assigned_staff), 2)
        self.assertIn("staff3", shift.assigned_staff)
        self.assertIn("staff4", shift.assigned_staff)
        self.assertEqual(shift.required_staff_count, 2)
        self.assertEqual(len(shift.required_roles), 1)
        self.assertIn("GROUND_STAFF", shift.required_roles)
        self.assertEqual(shift.status, "scheduled")
        self.assertEqual(len(shift.breaks), 1)
        self.assertEqual(shift.breaks[0]["break_type"], "Dinner")
        self.assertEqual(len(shift.notes), 1)
        self.assertEqual(shift.notes[0]["text"], "Evening briefing required")


if __name__ == "__main__":
    unittest.main()