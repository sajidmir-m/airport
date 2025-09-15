import unittest
from datetime import datetime, timedelta, date
from src.staff_management.schedule import Schedule, ScheduleEntry
from src.staff_management.shift import ShiftType


class TestScheduleEntry(unittest.TestCase):
    """Test cases for the ScheduleEntry class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.staff_id = "staff1"
        self.start_time = datetime.strptime("08:00", "%H:%M")
        self.end_time = datetime.strptime("16:00", "%H:%M")
        
        self.entry = ScheduleEntry(
            staff_id=self.staff_id,
            shift_type=ShiftType.MORNING,
            start_time=self.start_time,
            end_time=self.end_time,
            department="SEC",
            location="Terminal 1"
        )

    def test_initialization(self):
        """Test schedule entry initialization."""
        self.assertEqual(self.entry.staff_id, self.staff_id)
        self.assertEqual(self.entry.shift_type, ShiftType.MORNING)
        self.assertEqual(self.entry.start_time, self.start_time)
        self.assertEqual(self.entry.end_time, self.end_time)
        self.assertEqual(self.entry.department, "SEC")
        self.assertEqual(self.entry.location, "Terminal 1")
        self.assertIsNone(self.entry.recurrence_type)
        self.assertIsNone(self.entry.recurrence_pattern)
        self.assertEqual(self.entry.status, "active")
        self.assertEqual(len(self.entry.notes), 0)
        self.assertEqual(len(self.entry.generated_shift_ids), 0)
        self.assertIsNotNone(self.entry.entry_id)  # Should generate a UUID

    def test_set_recurrence_daily(self):
        """Test setting daily recurrence."""
        self.entry.set_recurrence("daily")
        self.assertEqual(self.entry.recurrence_type, "daily")
        self.assertIsNone(self.entry.recurrence_pattern)  # Daily has no pattern

    def test_set_recurrence_weekly(self):
        """Test setting weekly recurrence."""
        # Monday, Wednesday, Friday (0, 2, 4)
        self.entry.set_recurrence("weekly", [0, 2, 4])
        self.assertEqual(self.entry.recurrence_type, "weekly")
        self.assertEqual(self.entry.recurrence_pattern, [0, 2, 4])

    def test_set_recurrence_monthly(self):
        """Test setting monthly recurrence."""
        # 1st, 15th of each month
        self.entry.set_recurrence("monthly", [1, 15])
        self.assertEqual(self.entry.recurrence_type, "monthly")
        self.assertEqual(self.entry.recurrence_pattern, [1, 15])

    def test_update_status(self):
        """Test updating entry status."""
        self.assertEqual(self.entry.status, "active")
        
        # Update status
        self.entry.update_status("inactive")
        self.assertEqual(self.entry.status, "inactive")

    def test_add_note(self):
        """Test adding notes to entry."""
        # Add notes
        self.entry.add_note("Regular morning shift")
        self.entry.add_note("Requires security clearance")
        
        self.assertEqual(len(self.entry.notes), 2)
        self.assertEqual(self.entry.notes[0]["text"], "Regular morning shift")
        self.assertEqual(self.entry.notes[1]["text"], "Requires security clearance")
        
        # Check that notes contain timestamps
        for note in self.entry.notes:
            self.assertIn("timestamp", note)

    def test_add_generated_shift(self):
        """Test adding generated shift IDs."""
        self.assertEqual(len(self.entry.generated_shift_ids), 0)
        
        # Add shift IDs
        self.entry.add_generated_shift("shift1")
        self.entry.add_generated_shift("shift2")
        
        self.assertEqual(len(self.entry.generated_shift_ids), 2)
        self.assertIn("shift1", self.entry.generated_shift_ids)
        self.assertIn("shift2", self.entry.generated_shift_ids)

    def test_get_next_occurrence_daily(self):
        """Test getting next occurrence for daily recurrence."""
        self.entry.set_recurrence("daily")
        
        # Get next occurrence from today
        today = date.today()
        next_date = self.entry.get_next_occurrence(today)
        
        # Should be tomorrow
        expected_date = today + timedelta(days=1)
        self.assertEqual(next_date, expected_date)

    def test_get_next_occurrence_weekly(self):
        """Test getting next occurrence for weekly recurrence."""
        # Monday, Wednesday, Friday (0, 2, 4)
        self.entry.set_recurrence("weekly", [0, 2, 4])
        
        # Test from Sunday (weekday 6)
        test_date = date.today()
        while test_date.weekday() != 6:  # Find a Sunday
            test_date += timedelta(days=1)
        
        next_date = self.entry.get_next_occurrence(test_date)
        
        # Next occurrence should be Monday (next day)
        expected_date = test_date + timedelta(days=1)
        self.assertEqual(next_date, expected_date)
        
        # Test from Monday (weekday 0)
        test_date = date.today()
        while test_date.weekday() != 0:  # Find a Monday
            test_date += timedelta(days=1)
        
        next_date = self.entry.get_next_occurrence(test_date)
        
        # Next occurrence should be Wednesday (2 days later)
        expected_date = test_date + timedelta(days=2)
        self.assertEqual(next_date, expected_date)

    def test_get_next_occurrence_monthly(self):
        """Test getting next occurrence for monthly recurrence."""
        # 1st, 15th of each month
        self.entry.set_recurrence("monthly", [1, 15])
        
        # Test from 5th of month
        test_date = date.today().replace(day=5)
        
        next_date = self.entry.get_next_occurrence(test_date)
        
        # Next occurrence should be 15th of same month
        expected_date = test_date.replace(day=15)
        self.assertEqual(next_date, expected_date)
        
        # Test from 20th of month
        test_date = date.today().replace(day=20)
        
        next_date = self.entry.get_next_occurrence(test_date)
        
        # Next occurrence should be 1st of next month
        if test_date.month == 12:
            expected_date = date(test_date.year + 1, 1, 1)
        else:
            expected_date = date(test_date.year, test_date.month + 1, 1)
        self.assertEqual(next_date, expected_date)

    def test_get_occurrences_in_range(self):
        """Test getting occurrences within a date range."""
        # Monday, Wednesday, Friday (0, 2, 4)
        self.entry.set_recurrence("weekly", [0, 2, 4])
        
        # Find a Monday to start with
        start_date = date.today()
        while start_date.weekday() != 0:  # Find a Monday
            start_date += timedelta(days=1)
        
        # Range of 14 days (2 weeks)
        end_date = start_date + timedelta(days=13)
        
        occurrences = self.entry.get_occurrences_in_range(start_date, end_date)
        
        # Should have 6 occurrences (Mon, Wed, Fri for 2 weeks)
        self.assertEqual(len(occurrences), 6)
        
        # Check that all occurrences are on Mon, Wed, or Fri
        for occurrence in occurrences:
            self.assertIn(occurrence.weekday(), [0, 2, 4])

    def test_to_dict(self):
        """Test converting schedule entry to dictionary."""
        # Add some data to the entry
        self.entry.set_recurrence("weekly", [0, 2, 4])
        self.entry.add_note("Regular morning shift")
        self.entry.add_generated_shift("shift1")
        
        # Convert to dictionary
        entry_dict = self.entry.to_dict()
        
        # Check dictionary contents
        self.assertEqual(entry_dict["staff_id"], self.staff_id)
        self.assertEqual(entry_dict["shift_type"], ShiftType.MORNING.name)
        self.assertEqual(entry_dict["department"], "SEC")
        self.assertEqual(entry_dict["location"], "Terminal 1")
        self.assertEqual(entry_dict["recurrence_type"], "weekly")
        self.assertEqual(entry_dict["recurrence_pattern"], [0, 2, 4])
        self.assertEqual(entry_dict["status"], "active")
        self.assertEqual(len(entry_dict["notes"]), 1)
        self.assertEqual(len(entry_dict["generated_shift_ids"]), 1)

    def test_from_dict(self):
        """Test creating schedule entry from dictionary."""
        # Create an entry dictionary
        entry_dict = {
            "entry_id": "12345678-1234-5678-1234-567812345678",
            "staff_id": "staff2",
            "shift_type": "AFTERNOON",
            "start_time": "14:00",
            "end_time": "22:00",
            "department": "OPS",
            "location": "Terminal 2",
            "recurrence_type": "monthly",
            "recurrence_pattern": [1, 15],
            "status": "active",
            "notes": [
                {"text": "Afternoon shift", "timestamp": datetime.now().isoformat()}
            ],
            "generated_shift_ids": ["shift3", "shift4"]
        }
        
        # Create entry from dictionary
        entry = ScheduleEntry.from_dict(entry_dict)
        
        # Check entry attributes
        self.assertEqual(entry.entry_id, "12345678-1234-5678-1234-567812345678")
        self.assertEqual(entry.staff_id, "staff2")
        self.assertEqual(entry.shift_type, ShiftType.AFTERNOON)
        self.assertEqual(entry.start_time.hour, 14)
        self.assertEqual(entry.start_time.minute, 0)
        self.assertEqual(entry.end_time.hour, 22)
        self.assertEqual(entry.end_time.minute, 0)
        self.assertEqual(entry.department, "OPS")
        self.assertEqual(entry.location, "Terminal 2")
        self.assertEqual(entry.recurrence_type, "monthly")
        self.assertEqual(entry.recurrence_pattern, [1, 15])
        self.assertEqual(entry.status, "active")
        self.assertEqual(len(entry.notes), 1)
        self.assertEqual(entry.notes[0]["text"], "Afternoon shift")
        self.assertEqual(len(entry.generated_shift_ids), 2)
        self.assertIn("shift3", entry.generated_shift_ids)
        self.assertIn("shift4", entry.generated_shift_ids)


class TestSchedule(unittest.TestCase):
    """Test cases for the Schedule class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.schedule = Schedule()
        
        # Create some schedule entries
        self.entry1 = ScheduleEntry(
            staff_id="staff1",
            shift_type=ShiftType.MORNING,
            start_time=datetime.strptime("08:00", "%H:%M"),
            end_time=datetime.strptime("16:00", "%H:%M"),
            department="SEC"
        )
        self.entry1.set_recurrence("weekly", [0, 1, 2, 3, 4])  # Monday to Friday
        
        self.entry2 = ScheduleEntry(
            staff_id="staff2",
            shift_type=ShiftType.AFTERNOON,
            start_time=datetime.strptime("16:00", "%H:%M"),
            end_time=datetime.strptime("00:00", "%H:%M"),
            department="SEC"
        )
        self.entry2.set_recurrence("weekly", [0, 1, 2, 3, 4])  # Monday to Friday
        
        self.entry3 = ScheduleEntry(
            staff_id="staff3",
            shift_type=ShiftType.NIGHT,
            start_time=datetime.strptime("00:00", "%H:%M"),
            end_time=datetime.strptime("08:00", "%H:%M"),
            department="SEC"
        )
        self.entry3.set_recurrence("weekly", [0, 1, 2, 3, 4])  # Monday to Friday
        
        # Add entries to schedule
        self.schedule.add_entry(self.entry1)
        self.schedule.add_entry(self.entry2)
        self.schedule.add_entry(self.entry3)

    def test_initialization(self):
        """Test schedule initialization."""
        schedule = Schedule()
        self.assertEqual(len(schedule.entries), 0)
        self.assertIsNotNone(schedule.schedule_id)  # Should generate a UUID

    def test_add_entry(self):
        """Test adding entries to schedule."""
        # Check that entries were added in setUp
        self.assertEqual(len(self.schedule.entries), 3)
        
        # Add another entry
        entry4 = ScheduleEntry(
            staff_id="staff4",
            shift_type=ShiftType.MORNING,
            start_time=datetime.strptime("08:00", "%H:%M"),
            end_time=datetime.strptime("16:00", "%H:%M"),
            department="OPS"
        )
        self.schedule.add_entry(entry4)
        
        self.assertEqual(len(self.schedule.entries), 4)

    def test_remove_entry(self):
        """Test removing entries from schedule."""
        # Remove an entry
        self.schedule.remove_entry(self.entry2.entry_id)
        
        self.assertEqual(len(self.schedule.entries), 2)
        self.assertIn(self.entry1.entry_id, self.schedule.entries)
        self.assertNotIn(self.entry2.entry_id, self.schedule.entries)
        self.assertIn(self.entry3.entry_id, self.schedule.entries)
        
        # Try to remove non-existent entry
        self.schedule.remove_entry("non_existent_id")
        self.assertEqual(len(self.schedule.entries), 2)  # Should not change

    def test_get_entry(self):
        """Test getting entry by ID."""
        # Get existing entry
        entry = self.schedule.get_entry(self.entry1.entry_id)
        self.assertEqual(entry.staff_id, "staff1")
        
        # Try to get non-existent entry
        entry = self.schedule.get_entry("non_existent_id")
        self.assertIsNone(entry)

    def test_get_entries_by_staff(self):
        """Test getting entries by staff ID."""
        # Get entries for staff1
        entries = self.schedule.get_entries_by_staff("staff1")
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].entry_id, self.entry1.entry_id)
        
        # Get entries for non-existent staff
        entries = self.schedule.get_entries_by_staff("non_existent_staff")
        self.assertEqual(len(entries), 0)

    def test_get_entries_by_department(self):
        """Test getting entries by department."""
        # Get entries for SEC department
        entries = self.schedule.get_entries_by_department("SEC")
        self.assertEqual(len(entries), 3)
        
        # Add an entry for a different department
        entry4 = ScheduleEntry(
            staff_id="staff4",
            shift_type=ShiftType.MORNING,
            start_time=datetime.strptime("08:00", "%H:%M"),
            end_time=datetime.strptime("16:00", "%H:%M"),
            department="OPS"
        )
        self.schedule.add_entry(entry4)
        
        # Get entries for OPS department
        entries = self.schedule.get_entries_by_department("OPS")
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].entry_id, entry4.entry_id)
        
        # Get entries for non-existent department
        entries = self.schedule.get_entries_by_department("non_existent_dept")
        self.assertEqual(len(entries), 0)

    def test_get_entries_by_date_range(self):
        """Test getting entries by date range."""
        # Find a Monday to start with
        start_date = date.today()
        while start_date.weekday() != 0:  # Find a Monday
            start_date += timedelta(days=1)
        
        # Range of 5 days (Monday to Friday)
        end_date = start_date + timedelta(days=4)
        
        # Get entries for this range
        entries = self.schedule.get_entries_by_date_range(start_date, end_date)
        
        # Should have all 3 entries since they all recur on weekdays
        self.assertEqual(len(entries), 3)
        
        # Change entry3 to weekends only
        self.entry3.set_recurrence("weekly", [5, 6])  # Saturday and Sunday
        
        # Get entries for weekday range again
        entries = self.schedule.get_entries_by_date_range(start_date, end_date)
        
        # Should have only 2 entries now
        self.assertEqual(len(entries), 2)

    def test_to_dict(self):
        """Test converting schedule to dictionary."""
        # Convert to dictionary
        schedule_dict = self.schedule.to_dict()
        
        # Check dictionary contents
        self.assertEqual(len(schedule_dict["entries"]), 3)
        
        # Check that entries are dictionaries
        for entry_id, entry_dict in schedule_dict["entries"].items():
            self.assertEqual(entry_dict["entry_id"], entry_id)

    def test_from_dict(self):
        """Test creating schedule from dictionary."""
        # Create a schedule dictionary
        schedule_dict = {
            "schedule_id": "12345678-1234-5678-1234-567812345678",
            "entries": {
                "entry1": {
                    "entry_id": "entry1",
                    "staff_id": "staff4",
                    "shift_type": "MORNING",
                    "start_time": "08:00",
                    "end_time": "16:00",
                    "department": "OPS",
                    "recurrence_type": "weekly",
                    "recurrence_pattern": [0, 2, 4],
                    "status": "active"
                },
                "entry2": {
                    "entry_id": "entry2",
                    "staff_id": "staff5",
                    "shift_type": "AFTERNOON",
                    "start_time": "16:00",
                    "end_time": "00:00",
                    "department": "OPS",
                    "recurrence_type": "weekly",
                    "recurrence_pattern": [1, 3],
                    "status": "active"
                }
            }
        }
        
        # Create schedule from dictionary
        schedule = Schedule.from_dict(schedule_dict)
        
        # Check schedule attributes
        self.assertEqual(schedule.schedule_id, "12345678-1234-5678-1234-567812345678")
        self.assertEqual(len(schedule.entries), 2)
        self.assertIn("entry1", schedule.entries)
        self.assertIn("entry2", schedule.entries)
        
        # Check entry details
        entry1 = schedule.get_entry("entry1")
        self.assertEqual(entry1.staff_id, "staff4")
        self.assertEqual(entry1.shift_type, ShiftType.MORNING)
        self.assertEqual(entry1.department, "OPS")
        self.assertEqual(entry1.recurrence_pattern, [0, 2, 4])
        
        entry2 = schedule.get_entry("entry2")
        self.assertEqual(entry2.staff_id, "staff5")
        self.assertEqual(entry2.shift_type, ShiftType.AFTERNOON)
        self.assertEqual(entry2.department, "OPS")
        self.assertEqual(entry2.recurrence_pattern, [1, 3])


if __name__ == "__main__":
    unittest.main()