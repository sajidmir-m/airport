import unittest
import os
import shutil
from datetime import datetime, date, timedelta
from src.staff_management.staff_manager import StaffManager
from src.staff_management.staff_member import StaffMember, StaffRole, StaffStatus
from src.staff_management.department import Department
from src.staff_management.shift import Shift, ShiftType
from src.staff_management.schedule import Schedule, ScheduleEntry
from src.staff_management.leave import Leave, LeaveType, LeaveStatus
from src.staff_management.performance_review import PerformanceReview, PerformanceRating
from src.staff_management.training import Training, TrainingStatus


class TestStaffManager(unittest.TestCase):
    """Test cases for the StaffManager class."""

    def setUp(self):
        """Set up test environment before each test."""
        # Create a temporary directory for test data
        self.test_data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_data")
        os.makedirs(self.test_data_dir, exist_ok=True)
        
        # Initialize the staff manager with the test data directory
        self.manager = StaffManager(self.test_data_dir)
        
        # Create test data
        self._create_test_data()

    def tearDown(self):
        """Clean up after each test."""
        # Remove the test data directory
        if os.path.exists(self.test_data_dir):
            shutil.rmtree(self.test_data_dir)

    def _create_test_data(self):
        """Create test data for the tests."""
        # Create staff members
        self.staff1 = StaffMember("John Doe", StaffRole.MANAGER)
        self.staff2 = StaffMember("Jane Smith", StaffRole.SECURITY)
        self.staff3 = StaffMember("Bob Johnson", StaffRole.GROUND_STAFF)
        
        # Add staff members to the manager
        self.manager.add_staff_member(self.staff1)
        self.manager.add_staff_member(self.staff2)
        self.manager.add_staff_member(self.staff3)
        
        # Create departments
        self.dept1 = Department("Operations", "OPS")
        self.dept2 = Department("Security", "SEC")
        
        # Add departments to the manager
        self.manager.add_department(self.dept1)
        self.manager.add_department(self.dept2)
        
        # Assign staff to departments
        self.manager.assign_staff_to_department(self.staff1.staff_id, self.dept1.code)
        self.manager.assign_staff_to_department(self.staff2.staff_id, self.dept2.code)
        self.manager.assign_staff_to_department(self.staff3.staff_id, self.dept1.code)
        
        # Set department managers
        self.manager.set_department_manager(self.dept1.code, self.staff1.staff_id)
        
        # Create shifts
        today = date.today()
        tomorrow = today + timedelta(days=1)
        
        self.shift1 = Shift(
            shift_type=ShiftType.MORNING,
            start_time=datetime.combine(today, datetime.strptime("08:00", "%H:%M").time()),
            end_time=datetime.combine(today, datetime.strptime("16:00", "%H:%M").time()),
            department=self.dept1.code
        )
        
        self.shift2 = Shift(
            shift_type=ShiftType.EVENING,
            start_time=datetime.combine(today, datetime.strptime("16:00", "%H:%M").time()),
            end_time=datetime.combine(today, datetime.strptime("00:00", "%H:%M").time()),
            department=self.dept2.code
        )
        
        self.shift3 = Shift(
            shift_type=ShiftType.MORNING,
            start_time=datetime.combine(tomorrow, datetime.strptime("08:00", "%H:%M").time()),
            end_time=datetime.combine(tomorrow, datetime.strptime("16:00", "%H:%M").time()),
            department=self.dept1.code
        )
        
        # Add shifts to the manager
        self.manager.add_shift(self.shift1)
        self.manager.add_shift(self.shift2)
        self.manager.add_shift(self.shift3)
        
        # Assign staff to shifts
        self.manager.assign_staff_to_shift(self.shift1.shift_id, self.staff1.staff_id)
        self.manager.assign_staff_to_shift(self.shift1.shift_id, self.staff3.staff_id)
        self.manager.assign_staff_to_shift(self.shift2.shift_id, self.staff2.staff_id)
        
        # Create schedule
        self.schedule = Schedule()
        
        # Create schedule entries
        entry1 = ScheduleEntry(
            staff_id=self.staff1.staff_id,
            shift_type=ShiftType.MORNING,
            start_time=datetime.strptime("08:00", "%H:%M"),
            end_time=datetime.strptime("16:00", "%H:%M"),
            department=self.dept1.code
        )
        entry1.set_recurrence("weekly", [0, 1, 2, 3, 4])  # Monday to Friday
        
        entry2 = ScheduleEntry(
            staff_id=self.staff2.staff_id,
            shift_type=ShiftType.EVENING,
            start_time=datetime.strptime("16:00", "%H:%M"),
            end_time=datetime.strptime("00:00", "%H:%M"),
            department=self.dept2.code
        )
        entry2.set_recurrence("weekly", [0, 1, 2, 3, 4])  # Monday to Friday
        
        # Add entries to the schedule
        self.schedule.add_entry(entry1)
        self.schedule.add_entry(entry2)
        
        # Add schedule to the manager
        self.manager.add_schedule(self.schedule)
        
        # Create leave requests
        next_week = today + timedelta(days=7)
        next_week_end = next_week + timedelta(days=5)
        
        self.leave1 = Leave(
            staff_id=self.staff1.staff_id,
            leave_type=LeaveType.VACATION,
            start_date=next_week,
            end_date=next_week_end,
            reason="Annual vacation"
        )
        
        self.leave2 = Leave(
            staff_id=self.staff2.staff_id,
            leave_type=LeaveType.SICK,
            start_date=today,
            end_date=today,
            reason="Not feeling well"
        )
        
        # Add leave requests to the manager
        self.manager.add_leave(self.leave1)
        self.manager.add_leave(self.leave2)
        
        # Update leave status
        self.manager.update_leave_status(self.leave2.leave_id, LeaveStatus.APPROVED, self.staff1.staff_id)
        
        # Create performance reviews
        last_month = today.replace(day=1) - timedelta(days=1)
        
        self.review1 = PerformanceReview(
            staff_id=self.staff2.staff_id,
            reviewer_id=self.staff1.staff_id,
            review_date=last_month,
            review_period_start=last_month.replace(day=1),
            review_period_end=last_month
        )
        
        # Add ratings to the review
        self.review1.add_rating("Job Knowledge", PerformanceRating.EXCEEDS_EXPECTATIONS)
        self.review1.add_rating("Quality of Work", PerformanceRating.MEETS_EXPECTATIONS)
        self.review1.add_rating("Attendance", PerformanceRating.OUTSTANDING)
        self.review1.calculate_overall_rating()
        
        # Add review to the manager
        self.manager.add_performance_review(self.review1)
        
        # Create training records
        last_week = today - timedelta(days=7)
        next_month = today.replace(day=1) + timedelta(days=32)
        next_month = next_month.replace(day=1)
        
        self.training1 = Training(
            staff_id=self.staff2.staff_id,
            training_name="Security Procedures",
            training_type="Safety",
            start_date=last_week,
            end_date=last_week + timedelta(days=2),
            status=TrainingStatus.COMPLETED
        )
        
        self.training2 = Training(
            staff_id=self.staff1.staff_id,
            training_name="Leadership Skills",
            training_type="Management",
            start_date=next_month,
            end_date=next_month + timedelta(days=3),
            status=TrainingStatus.SCHEDULED
        )
        
        # Set training details
        self.training1.set_training_details(
            description="Basic security procedures training",
            provider="Airport Security Academy",
            is_certification=True
        )
        self.training1.set_certification_details(
            certification_id="SEC-CERT-123",
            certification_expiry=today + timedelta(days=365)
        )
        self.training1.complete_training(
            completion_date=last_week + timedelta(days=2),
            score=92.5,
            passed=True
        )
        
        # Add training records to the manager
        self.manager.add_training(self.training1)
        self.manager.add_training(self.training2)

    def test_staff_management(self):
        """Test staff management functionality."""
        # Test getting staff by ID
        staff = self.manager.get_staff_member(self.staff1.staff_id)
        self.assertEqual(staff.name, "John Doe")
        
        # Test getting staff by badge
        self.staff1.badge_number = "M001"
        staff = self.manager.get_staff_by_badge("M001")
        self.assertEqual(staff.staff_id, self.staff1.staff_id)
        
        # Test getting staff by role
        security_staff = self.manager.get_staff_by_role(StaffRole.SECURITY)
        self.assertEqual(len(security_staff), 1)
        self.assertEqual(security_staff[0].staff_id, self.staff2.staff_id)
        
        # Test getting staff by status
        active_staff = self.manager.get_staff_by_status(StaffStatus.ACTIVE)
        self.assertEqual(len(active_staff), 3)  # All staff are active by default
        
        # Test updating staff status
        self.manager.update_staff_status(self.staff3.staff_id, StaffStatus.ON_LEAVE)
        staff = self.manager.get_staff_member(self.staff3.staff_id)
        self.assertEqual(staff.status, StaffStatus.ON_LEAVE)
        
        # Test updating staff role
        self.manager.update_staff_role(self.staff3.staff_id, StaffRole.SUPERVISOR)
        staff = self.manager.get_staff_member(self.staff3.staff_id)
        self.assertEqual(staff.role, StaffRole.SUPERVISOR)

    def test_department_management(self):
        """Test department management functionality."""
        # Test getting department by code
        dept = self.manager.get_department(self.dept1.code)
        self.assertEqual(dept.name, "Operations")
        
        # Test getting departments by manager
        manager_depts = self.manager.get_departments_by_manager(self.staff1.staff_id)
        self.assertEqual(len(manager_depts), 1)
        self.assertEqual(manager_depts[0].code, self.dept1.code)
        
        # Test getting staff by department
        ops_staff = self.manager.get_staff_by_department(self.dept1.code)
        self.assertEqual(len(ops_staff), 2)  # staff1 and staff3
        
        # Test removing staff from department
        self.manager.remove_staff_from_department(self.staff3.staff_id, self.dept1.code)
        ops_staff = self.manager.get_staff_by_department(self.dept1.code)
        self.assertEqual(len(ops_staff), 1)  # Only staff1 now

    def test_shift_management(self):
        """Test shift management functionality."""
        # Test getting shift by ID
        shift = self.manager.get_shift(self.shift1.shift_id)
        self.assertEqual(shift.shift_type, ShiftType.MORNING)
        
        # Test getting shifts by date
        today = date.today()
        today_shifts = self.manager.get_shifts_by_date(today)
        self.assertEqual(len(today_shifts), 2)  # shift1 and shift2
        
        # Test getting shifts by department
        ops_shifts = self.manager.get_shifts_by_department(self.dept1.code)
        self.assertEqual(len(ops_shifts), 2)  # shift1 and shift3
        
        # Test getting shifts by staff
        staff1_shifts = self.manager.get_shifts_by_staff(self.staff1.staff_id)
        self.assertEqual(len(staff1_shifts), 1)  # shift1
        
        # Test removing staff from shift
        self.manager.remove_staff_from_shift(self.shift1.shift_id, self.staff1.staff_id)
        staff1_shifts = self.manager.get_shifts_by_staff(self.staff1.staff_id)
        self.assertEqual(len(staff1_shifts), 0)  # No shifts

    def test_schedule_management(self):
        """Test schedule management functionality."""
        # Test getting schedule by ID
        schedule = self.manager.get_schedule(self.schedule.schedule_id)
        self.assertEqual(len(schedule.entries), 2)
        
        # Test getting schedule by staff
        staff1_schedule = self.manager.get_schedule_by_staff(self.staff1.staff_id)
        self.assertIsNotNone(staff1_schedule)
        
        # Test getting schedule entries by date range
        today = date.today()
        next_week = today + timedelta(days=7)
        entries = self.manager.get_schedule_entries_by_date_range(today, next_week)
        self.assertGreater(len(entries), 0)
        
        # Test generating shifts from schedule
        today = date.today()
        tomorrow = today + timedelta(days=1)
        shift_ids = self.manager.generate_shifts_from_schedule(
            self.schedule.schedule_id, today, tomorrow)
        self.assertGreater(len(shift_ids), 0)

    def test_leave_management(self):
        """Test leave management functionality."""
        # Test getting leave by ID
        leave = self.manager.get_leave(self.leave1.leave_id)
        self.assertEqual(leave.leave_type, LeaveType.VACATION)
        
        # Test getting leaves by staff
        staff1_leaves = self.manager.get_leaves_by_staff(self.staff1.staff_id)
        self.assertEqual(len(staff1_leaves), 1)
        
        # Test getting leaves by date range
        today = date.today()
        next_month = today + timedelta(days=30)
        leaves = self.manager.get_leaves_by_date_range(today, next_month)
        self.assertEqual(len(leaves), 2)  # Both leave1 and leave2 fall in this range
        
        # Test getting leaves by status
        approved_leaves = self.manager.get_leaves_by_status(LeaveStatus.APPROVED)
        self.assertEqual(len(approved_leaves), 1)  # Only leave2 is approved
        
        # Test updating leave status
        self.manager.update_leave_status(self.leave1.leave_id, LeaveStatus.APPROVED, self.staff1.staff_id)
        leave = self.manager.get_leave(self.leave1.leave_id)
        self.assertEqual(leave.status, LeaveStatus.APPROVED)
        
        # Test checking leave conflicts
        next_week = today + timedelta(days=7)
        next_week_end = next_week + timedelta(days=5)
        conflicts = self.manager.check_leave_conflicts(
            self.staff1.staff_id, next_week, next_week_end)
        self.assertEqual(len(conflicts), 1)  # Conflicts with leave1

    def test_performance_review_management(self):
        """Test performance review management functionality."""
        # Test getting performance review by ID
        review = self.manager.get_performance_review(self.review1.review_id)
        self.assertEqual(review.staff_id, self.staff2.staff_id)
        
        # Test getting performance reviews by staff
        staff2_reviews = self.manager.get_performance_reviews_by_staff(self.staff2.staff_id)
        self.assertEqual(len(staff2_reviews), 1)
        
        # Test getting performance reviews by reviewer
        reviewer_reviews = self.manager.get_performance_reviews_by_reviewer(self.staff1.staff_id)
        self.assertEqual(len(reviewer_reviews), 1)
        
        # Test getting performance reviews by date range
        today = date.today()
        last_month = today.replace(day=1) - timedelta(days=1)
        month_start = last_month.replace(day=1)
        reviews = self.manager.get_performance_reviews_by_date_range(month_start, last_month)
        self.assertEqual(len(reviews), 1)
        
        # Test getting staff average rating
        avg_rating = self.manager.get_staff_average_rating(self.staff2.staff_id)
        self.assertGreater(avg_rating, 0)

    def test_training_management(self):
        """Test training management functionality."""
        # Test getting training by ID
        training = self.manager.get_training(self.training1.training_id)
        self.assertEqual(training.training_name, "Security Procedures")
        
        # Test getting trainings by staff
        staff2_trainings = self.manager.get_trainings_by_staff(self.staff2.staff_id)
        self.assertEqual(len(staff2_trainings), 1)
        
        # Test getting trainings by type
        safety_trainings = self.manager.get_trainings_by_type("Safety")
        self.assertEqual(len(safety_trainings), 1)
        
        # Test getting trainings by status
        completed_trainings = self.manager.get_trainings_by_status(TrainingStatus.COMPLETED)
        self.assertEqual(len(completed_trainings), 1)
        
        # Test getting expired certifications
        expired = self.manager.get_expired_certifications()
        self.assertEqual(len(expired), 0)  # None are expired yet
        
        # Test getting certifications due for renewal
        due_for_renewal = self.manager.get_certifications_due_for_renewal(days_threshold=400)
        self.assertEqual(len(due_for_renewal), 1)  # training1 expires in 365 days
        
        # Test updating training status
        self.manager.update_training_status(self.training2.training_id, TrainingStatus.IN_PROGRESS)
        training = self.manager.get_training(self.training2.training_id)
        self.assertEqual(training.status, TrainingStatus.IN_PROGRESS)

    def test_data_persistence(self):
        """Test data persistence functionality."""
        # Test saving data
        result = self.manager.save_data()
        self.assertTrue(result)
        
        # Check that files were created
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "staff_members.json")))
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "departments.json")))
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "shifts.json")))
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "schedules.json")))
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "leaves.json")))
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "performance_reviews.json")))
        self.assertTrue(os.path.exists(os.path.join(self.test_data_dir, "trainings.json")))
        
        # Create a new manager and load the data
        new_manager = StaffManager(self.test_data_dir)
        result = new_manager.load_data()
        self.assertTrue(result)
        
        # Check that the data was loaded correctly
        self.assertEqual(len(new_manager.staff_members), len(self.manager.staff_members))
        self.assertEqual(len(new_manager.departments), len(self.manager.departments))
        self.assertEqual(len(new_manager.shifts), len(self.manager.shifts))
        self.assertEqual(len(new_manager.schedules), len(self.manager.schedules))
        self.assertEqual(len(new_manager.leaves), len(self.manager.leaves))
        self.assertEqual(len(new_manager.performance_reviews), len(self.manager.performance_reviews))
        self.assertEqual(len(new_manager.trainings), len(self.manager.trainings))

    def test_statistics_and_reports(self):
        """Test statistics and reports functionality."""
        # Test getting staff count by role
        role_counts = self.manager.get_staff_count_by_role()
        self.assertEqual(role_counts["Manager"], 1)
        self.assertEqual(role_counts["Security"], 1)
        
        # Test getting staff count by department
        dept_counts = self.manager.get_staff_count_by_department()
        self.assertEqual(dept_counts[self.dept1.code], 2)  # staff1 and staff3
        self.assertEqual(dept_counts[self.dept2.code], 1)  # staff2
        
        # Test getting leave statistics
        leave_stats = self.manager.get_leave_statistics()
        self.assertEqual(leave_stats["total_leaves"], 2)
        
        # Test getting training statistics
        training_stats = self.manager.get_training_statistics()
        self.assertGreaterEqual(training_stats["total_trainings"], 1)
        
        # Test getting performance statistics
        perf_stats = self.manager.get_performance_statistics()
        self.assertEqual(perf_stats["total_reviews"], 1)
        
        # Test getting staffing gaps
        today = date.today()
        gaps = self.manager.get_staffing_gaps(today)
        self.assertIsNotNone(gaps)


if __name__ == "__main__":
    unittest.main()