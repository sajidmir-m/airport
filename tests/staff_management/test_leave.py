import unittest
from datetime import datetime, timedelta
from src.staff_management.leave import Leave, LeaveType, LeaveStatus


class TestLeave(unittest.TestCase):
    """Test cases for the Leave class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.staff_id = "staff1"
        self.start_date = datetime.now().date()
        self.end_date = self.start_date + timedelta(days=5)
        
        self.leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.ANNUAL,
            start_date=self.start_date,
            end_date=self.end_date,
            reason="Annual vacation"
        )

    def test_initialization(self):
        """Test leave initialization."""
        self.assertEqual(self.leave.staff_id, self.staff_id)
        self.assertEqual(self.leave.leave_type, LeaveType.ANNUAL)
        self.assertEqual(self.leave.start_date, self.start_date)
        self.assertEqual(self.leave.end_date, self.end_date)
        self.assertEqual(self.leave.reason, "Annual vacation")
        self.assertEqual(self.leave.status, LeaveStatus.PENDING)
        self.assertEqual(len(self.leave.notes), 0)
        self.assertEqual(len(self.leave.attachments), 0)
        self.assertFalse(self.leave.half_day)
        self.assertIsNotNone(self.leave.leave_id)  # Should generate a UUID

    def test_update_status(self):
        """Test updating leave status."""
        self.assertEqual(self.leave.status, LeaveStatus.PENDING)
        
        # Update status to approved
        self.leave.update_status(LeaveStatus.APPROVED, "Approved by manager")
        self.assertEqual(self.leave.status, LeaveStatus.APPROVED)
        
        # Check that status history is updated
        self.assertEqual(len(self.leave.status_history), 2)  # Initial + update
        self.assertEqual(self.leave.status_history[0]["status"], LeaveStatus.PENDING)
        self.assertEqual(self.leave.status_history[1]["status"], LeaveStatus.APPROVED)
        self.assertEqual(self.leave.status_history[1]["comment"], "Approved by manager")
        
        # Update status to cancelled
        self.leave.update_status(LeaveStatus.CANCELLED, "Cancelled by staff")
        self.assertEqual(self.leave.status, LeaveStatus.CANCELLED)
        
        # Check that status history is updated again
        self.assertEqual(len(self.leave.status_history), 3)  # Initial + 2 updates
        self.assertEqual(self.leave.status_history[2]["status"], LeaveStatus.CANCELLED)
        self.assertEqual(self.leave.status_history[2]["comment"], "Cancelled by staff")

    def test_add_note(self):
        """Test adding notes to leave."""
        # Add notes
        self.leave.add_note("Requested early approval")
        self.leave.add_note("Backup staff arranged")
        
        self.assertEqual(len(self.leave.notes), 2)
        self.assertEqual(self.leave.notes[0]["text"], "Requested early approval")
        self.assertEqual(self.leave.notes[1]["text"], "Backup staff arranged")
        
        # Check that notes contain timestamps
        for note in self.leave.notes:
            self.assertIn("timestamp", note)

    def test_add_attachment(self):
        """Test adding attachments to leave."""
        # Add attachments
        self.leave.add_attachment("medical_certificate.pdf", "path/to/medical_certificate.pdf")
        self.leave.add_attachment("travel_itinerary.pdf", "path/to/travel_itinerary.pdf")
        
        self.assertEqual(len(self.leave.attachments), 2)
        self.assertEqual(self.leave.attachments[0]["name"], "medical_certificate.pdf")
        self.assertEqual(self.leave.attachments[0]["path"], "path/to/medical_certificate.pdf")
        self.assertEqual(self.leave.attachments[1]["name"], "travel_itinerary.pdf")
        self.assertEqual(self.leave.attachments[1]["path"], "path/to/travel_itinerary.pdf")

    def test_set_half_day(self):
        """Test setting half-day leave."""
        # Initially not half-day
        self.assertFalse(self.leave.half_day)
        
        # Set to half-day
        self.leave.set_half_day(True, "AM")
        self.assertTrue(self.leave.half_day)
        self.assertEqual(self.leave.half_day_part, "AM")
        
        # Change half-day part
        self.leave.set_half_day(True, "PM")
        self.assertTrue(self.leave.half_day)
        self.assertEqual(self.leave.half_day_part, "PM")
        
        # Unset half-day
        self.leave.set_half_day(False)
        self.assertFalse(self.leave.half_day)
        self.assertIsNone(self.leave.half_day_part)

    def test_calculate_duration(self):
        """Test calculating leave duration."""
        # Regular leave (6 days including start and end dates)
        duration = self.leave.calculate_duration()
        self.assertEqual(duration, 6)
        
        # Half-day leave
        self.leave.set_half_day(True, "AM")
        duration = self.leave.calculate_duration()
        self.assertEqual(duration, 5.5)  # 5 full days + 0.5 half day
        
        # Single day leave
        single_day_leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.SICK,
            start_date=self.start_date,
            end_date=self.start_date,  # Same day
            reason="Sick day"
        )
        duration = single_day_leave.calculate_duration()
        self.assertEqual(duration, 1)
        
        # Single day half-day leave
        single_day_leave.set_half_day(True, "PM")
        duration = single_day_leave.calculate_duration()
        self.assertEqual(duration, 0.5)

    def test_calculate_working_days(self):
        """Test calculating working days in leave period (excluding weekends)."""
        # Create a leave that spans multiple weeks
        # Find a Monday to start with
        monday = datetime.now().date()
        while monday.weekday() != 0:  # 0 is Monday
            monday += timedelta(days=1)
        
        # Create a leave from Monday to next Friday (10 days total, 8 working days)
        multi_week_leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.ANNUAL,
            start_date=monday,
            end_date=monday + timedelta(days=11),  # Next Friday
            reason="Extended vacation"
        )
        
        working_days = multi_week_leave.calculate_working_days()
        self.assertEqual(working_days, 10)  # 10 working days (excluding weekends)
        
        # Half-day leave
        multi_week_leave.set_half_day(True, "AM")
        working_days = multi_week_leave.calculate_working_days()
        self.assertEqual(working_days, 9.5)  # 9 full days + 0.5 half day

    def test_check_overlap(self):
        """Test checking for overlap with another leave."""
        # Create another leave that overlaps
        overlapping_leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.SICK,
            start_date=self.start_date + timedelta(days=3),  # Starts during first leave
            end_date=self.start_date + timedelta(days=8),  # Ends after first leave
            reason="Sick leave"
        )
        
        # Check overlap
        self.assertTrue(self.leave.check_overlap(overlapping_leave))
        self.assertTrue(overlapping_leave.check_overlap(self.leave))
        
        # Create a leave that doesn't overlap
        non_overlapping_leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.ANNUAL,
            start_date=self.end_date + timedelta(days=1),  # Starts after first leave ends
            end_date=self.end_date + timedelta(days=5),
            reason="Another vacation"
        )
        
        # Check no overlap
        self.assertFalse(self.leave.check_overlap(non_overlapping_leave))
        self.assertFalse(non_overlapping_leave.check_overlap(self.leave))
        
        # Create a leave that starts on the same day first leave ends
        edge_case_leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.ANNUAL,
            start_date=self.end_date,  # Same day as first leave ends
            end_date=self.end_date + timedelta(days=5),
            reason="Edge case vacation"
        )
        
        # Check overlap (same day counts as overlap)
        self.assertTrue(self.leave.check_overlap(edge_case_leave))
        self.assertTrue(edge_case_leave.check_overlap(self.leave))

    def test_is_active(self):
        """Test checking if leave is active."""
        # Pending leave in the future
        future_start = datetime.now().date() + timedelta(days=10)
        future_end = future_start + timedelta(days=5)
        future_leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.ANNUAL,
            start_date=future_start,
            end_date=future_end,
            reason="Future vacation"
        )
        
        # Not active yet (pending and in future)
        self.assertFalse(future_leave.is_active())
        
        # Approve the leave
        future_leave.update_status(LeaveStatus.APPROVED)
        
        # Still not active (approved but in future)
        self.assertFalse(future_leave.is_active())
        
        # Create a leave that spans current date
        current_start = datetime.now().date() - timedelta(days=2)
        current_end = datetime.now().date() + timedelta(days=2)
        current_leave = Leave(
            staff_id=self.staff_id,
            leave_type=LeaveType.ANNUAL,
            start_date=current_start,
            end_date=current_end,
            reason="Current vacation"
        )
        
        # Not active yet (pending)
        self.assertFalse(current_leave.is_active())
        
        # Approve the leave
        current_leave.update_status(LeaveStatus.APPROVED)
        
        # Now active (approved and current date within range)
        self.assertTrue(current_leave.is_active())
        
        # Reject the leave
        current_leave.update_status(LeaveStatus.REJECTED)
        
        # Not active (rejected)
        self.assertFalse(current_leave.is_active())

    def test_to_dict(self):
        """Test converting leave to dictionary."""
        # Add some data to the leave
        self.leave.update_status(LeaveStatus.APPROVED, "Approved by manager")
        self.leave.add_note("Requested early approval")
        self.leave.add_attachment("medical_certificate.pdf", "path/to/medical_certificate.pdf")
        self.leave.set_half_day(True, "PM")
        
        # Convert to dictionary
        leave_dict = self.leave.to_dict()
        
        # Check dictionary contents
        self.assertEqual(leave_dict["staff_id"], self.staff_id)
        self.assertEqual(leave_dict["leave_type"], LeaveType.ANNUAL.name)
        self.assertEqual(leave_dict["reason"], "Annual vacation")
        self.assertEqual(leave_dict["status"], LeaveStatus.APPROVED.name)
        self.assertEqual(len(leave_dict["status_history"]), 2)
        self.assertEqual(len(leave_dict["notes"]), 1)
        self.assertEqual(len(leave_dict["attachments"]), 1)
        self.assertTrue(leave_dict["half_day"])
        self.assertEqual(leave_dict["half_day_part"], "PM")

    def test_from_dict(self):
        """Test creating leave from dictionary."""
        # Create a leave dictionary
        leave_dict = {
            "leave_id": "12345678-1234-5678-1234-567812345678",
            "staff_id": "staff2",
            "leave_type": "SICK",
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "reason": "Sick leave",
            "status": "APPROVED",
            "status_history": [
                {"status": "PENDING", "timestamp": datetime.now().isoformat()},
                {"status": "APPROVED", "timestamp": datetime.now().isoformat(), "comment": "Approved by manager"}
            ],
            "notes": [
                {"text": "Doctor's note provided", "timestamp": datetime.now().isoformat()}
            ],
            "attachments": [
                {"name": "medical_certificate.pdf", "path": "path/to/medical_certificate.pdf"}
            ],
            "half_day": True,
            "half_day_part": "AM"
        }
        
        # Create leave from dictionary
        leave = Leave.from_dict(leave_dict)
        
        # Check leave attributes
        self.assertEqual(leave.leave_id, "12345678-1234-5678-1234-567812345678")
        self.assertEqual(leave.staff_id, "staff2")
        self.assertEqual(leave.leave_type, LeaveType.SICK)
        self.assertEqual(leave.start_date, self.start_date)
        self.assertEqual(leave.end_date, self.end_date)
        self.assertEqual(leave.reason, "Sick leave")
        self.assertEqual(leave.status, LeaveStatus.APPROVED)
        self.assertEqual(len(leave.status_history), 2)
        self.assertEqual(leave.status_history[1]["comment"], "Approved by manager")
        self.assertEqual(len(leave.notes), 1)
        self.assertEqual(leave.notes[0]["text"], "Doctor's note provided")
        self.assertEqual(len(leave.attachments), 1)
        self.assertEqual(leave.attachments[0]["name"], "medical_certificate.pdf")
        self.assertTrue(leave.half_day)
        self.assertEqual(leave.half_day_part, "AM")


if __name__ == "__main__":
    unittest.main()