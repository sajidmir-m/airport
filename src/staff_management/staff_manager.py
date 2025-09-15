from datetime import datetime, date, timedelta
from typing import Dict, List, Optional, Tuple, Set, Any
import json
import os
import uuid

from .staff_member import StaffMember, StaffRole, StaffStatus
from .department import Department
from .shift import Shift, ShiftType
from .schedule import Schedule, ScheduleEntry
from .leave import Leave, LeaveType, LeaveStatus
from .performance_review import PerformanceReview, PerformanceRating
from .training import Training, TrainingStatus


class StaffManager:
    """Class for managing staff, departments, shifts, schedules, leave, performance reviews, and training."""

    def __init__(self, data_dir: str = None):
        """
        Initialize the staff manager.
        
        Args:
            data_dir: Directory for storing data files
        """
        self.staff_members: Dict[str, StaffMember] = {}
        self.departments: Dict[str, Department] = {}
        self.shifts: Dict[str, Shift] = {}
        self.schedules: Dict[str, Schedule] = {}
        self.leaves: Dict[str, Leave] = {}
        self.performance_reviews: Dict[str, PerformanceReview] = {}
        self.trainings: Dict[str, Training] = {}
        
        self.data_dir = data_dir or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(self.data_dir, exist_ok=True)

    # Staff Member Management
    def add_staff_member(self, staff_member: StaffMember) -> str:
        """
        Add a staff member.
        
        Args:
            staff_member: StaffMember object
            
        Returns:
            ID of the added staff member
        """
        self.staff_members[staff_member.staff_id] = staff_member
        return staff_member.staff_id

    def get_staff_member(self, staff_id: str) -> Optional[StaffMember]:
        """
        Get a staff member by ID.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            StaffMember object or None if not found
        """
        return self.staff_members.get(staff_id)

    def get_staff_by_badge(self, badge_number: str) -> Optional[StaffMember]:
        """
        Get a staff member by badge number.
        
        Args:
            badge_number: Badge number of the staff member
            
        Returns:
            StaffMember object or None if not found
        """
        for staff in self.staff_members.values():
            if staff.badge_number == badge_number:
                return staff
        return None

    def get_staff_by_role(self, role: StaffRole) -> List[StaffMember]:
        """
        Get staff members by role.
        
        Args:
            role: Role of the staff members
            
        Returns:
            List of StaffMember objects
        """
        return [staff for staff in self.staff_members.values() if staff.role == role]

    def get_staff_by_status(self, status: StaffStatus) -> List[StaffMember]:
        """
        Get staff members by status.
        
        Args:
            status: Status of the staff members
            
        Returns:
            List of StaffMember objects
        """
        return [staff for staff in self.staff_members.values() if staff.status == status]

    def get_staff_by_department(self, department_code: str) -> List[StaffMember]:
        """
        Get staff members by department.
        
        Args:
            department_code: Code of the department
            
        Returns:
            List of StaffMember objects
        """
        return [staff for staff in self.staff_members.values() 
                if department_code in staff.departments]

    def update_staff_status(self, staff_id: str, status: StaffStatus) -> bool:
        """
        Update the status of a staff member.
        
        Args:
            staff_id: ID of the staff member
            status: New status
            
        Returns:
            True if successful, False otherwise
        """
        staff = self.get_staff_member(staff_id)
        if staff:
            staff.update_status(status)
            return True
        return False

    def update_staff_role(self, staff_id: str, role: StaffRole) -> bool:
        """
        Update the role of a staff member.
        
        Args:
            staff_id: ID of the staff member
            role: New role
            
        Returns:
            True if successful, False otherwise
        """
        staff = self.get_staff_member(staff_id)
        if staff:
            staff.update_role(role)
            return True
        return False

    # Department Management
    def add_department(self, department: Department) -> str:
        """
        Add a department.
        
        Args:
            department: Department object
            
        Returns:
            Code of the added department
        """
        self.departments[department.code] = department
        return department.code

    def get_department(self, code: str) -> Optional[Department]:
        """
        Get a department by code.
        
        Args:
            code: Code of the department
            
        Returns:
            Department object or None if not found
        """
        return self.departments.get(code)

    def get_departments_by_manager(self, manager_id: str) -> List[Department]:
        """
        Get departments by manager.
        
        Args:
            manager_id: ID of the manager
            
        Returns:
            List of Department objects
        """
        return [dept for dept in self.departments.values() 
                if dept.manager_id == manager_id]

    def assign_staff_to_department(self, staff_id: str, department_code: str) -> bool:
        """
        Assign a staff member to a department.
        
        Args:
            staff_id: ID of the staff member
            department_code: Code of the department
            
        Returns:
            True if successful, False otherwise
        """
        staff = self.get_staff_member(staff_id)
        department = self.get_department(department_code)
        
        if staff and department:
            staff.add_department(department_code)
            department.add_staff(staff_id)
            return True
        return False

    def remove_staff_from_department(self, staff_id: str, department_code: str) -> bool:
        """
        Remove a staff member from a department.
        
        Args:
            staff_id: ID of the staff member
            department_code: Code of the department
            
        Returns:
            True if successful, False otherwise
        """
        staff = self.get_staff_member(staff_id)
        department = self.get_department(department_code)
        
        if staff and department:
            staff.remove_department(department_code)
            department.remove_staff(staff_id)
            return True
        return False

    def set_department_manager(self, department_code: str, manager_id: str) -> bool:
        """
        Set the manager of a department.
        
        Args:
            department_code: Code of the department
            manager_id: ID of the manager
            
        Returns:
            True if successful, False otherwise
        """
        department = self.get_department(department_code)
        manager = self.get_staff_member(manager_id)
        
        if department and manager:
            department.set_manager(manager_id)
            return True
        return False

    # Shift Management
    def add_shift(self, shift: Shift) -> str:
        """
        Add a shift.
        
        Args:
            shift: Shift object
            
        Returns:
            ID of the added shift
        """
        self.shifts[shift.shift_id] = shift
        return shift.shift_id

    def get_shift(self, shift_id: str) -> Optional[Shift]:
        """
        Get a shift by ID.
        
        Args:
            shift_id: ID of the shift
            
        Returns:
            Shift object or None if not found
        """
        return self.shifts.get(shift_id)

    def get_shifts_by_date(self, shift_date: date) -> List[Shift]:
        """
        Get shifts by date.
        
        Args:
            shift_date: Date of the shifts
            
        Returns:
            List of Shift objects
        """
        return [shift for shift in self.shifts.values() 
                if shift.start_time.date() <= shift_date <= shift.end_time.date()]

    def get_shifts_by_department(self, department_code: str) -> List[Shift]:
        """
        Get shifts by department.
        
        Args:
            department_code: Code of the department
            
        Returns:
            List of Shift objects
        """
        return [shift for shift in self.shifts.values() 
                if shift.department == department_code]

    def get_shifts_by_staff(self, staff_id: str) -> List[Shift]:
        """
        Get shifts by staff member.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            List of Shift objects
        """
        return [shift for shift in self.shifts.values() 
                if staff_id in shift.assigned_staff]

    def assign_staff_to_shift(self, shift_id: str, staff_id: str) -> bool:
        """
        Assign a staff member to a shift.
        
        Args:
            shift_id: ID of the shift
            staff_id: ID of the staff member
            
        Returns:
            True if successful, False otherwise
        """
        shift = self.get_shift(shift_id)
        staff = self.get_staff_member(staff_id)
        
        if shift and staff:
            shift.assign_staff(staff_id)
            staff.add_shift(shift_id)
            return True
        return False

    def remove_staff_from_shift(self, shift_id: str, staff_id: str) -> bool:
        """
        Remove a staff member from a shift.
        
        Args:
            shift_id: ID of the shift
            staff_id: ID of the staff member
            
        Returns:
            True if successful, False otherwise
        """
        shift = self.get_shift(shift_id)
        staff = self.get_staff_member(staff_id)
        
        if shift and staff:
            shift.remove_staff(staff_id)
            staff.remove_shift(shift_id)
            return True
        return False

    # Schedule Management
    def add_schedule(self, schedule: Schedule) -> str:
        """
        Add a schedule.
        
        Args:
            schedule: Schedule object
            
        Returns:
            ID of the added schedule
        """
        self.schedules[schedule.schedule_id] = schedule
        return schedule.schedule_id

    def get_schedule(self, schedule_id: str) -> Optional[Schedule]:
        """
        Get a schedule by ID.
        
        Args:
            schedule_id: ID of the schedule
            
        Returns:
            Schedule object or None if not found
        """
        return self.schedules.get(schedule_id)

    def get_schedule_by_staff(self, staff_id: str) -> Optional[Schedule]:
        """
        Get a schedule by staff member.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            Schedule object or None if not found
        """
        for schedule in self.schedules.values():
            for entry in schedule.entries:
                if entry.staff_id == staff_id:
                    return schedule
        return None

    def get_schedule_entries_by_date_range(self, start_date: date, end_date: date) -> List[ScheduleEntry]:
        """
        Get schedule entries by date range.
        
        Args:
            start_date: Start date of the range
            end_date: End date of the range
            
        Returns:
            List of ScheduleEntry objects
        """
        entries = []
        for schedule in self.schedules.values():
            entries.extend(schedule.get_entries_by_date_range(start_date, end_date))
        return entries

    def generate_shifts_from_schedule(self, schedule_id: str, 
                                    start_date: date, end_date: date) -> List[str]:
        """
        Generate shifts from a schedule for a date range.
        
        Args:
            schedule_id: ID of the schedule
            start_date: Start date of the range
            end_date: End date of the range
            
        Returns:
            List of generated shift IDs
        """
        schedule = self.get_schedule(schedule_id)
        if not schedule:
            return []
        
        shift_ids = []
        current_date = start_date
        
        while current_date <= end_date:
            # Get entries that apply to this date
            applicable_entries = []
            for entry in schedule.entries:
                occurrences = entry.get_occurrences_in_range(current_date, current_date)
                if occurrences:
                    applicable_entries.append(entry)
            
            # Create shifts for each applicable entry
            for entry in applicable_entries:
                shift = Shift(
                    shift_type=entry.shift_type,
                    start_time=datetime.combine(current_date, entry.start_time.time()),
                    end_time=datetime.combine(current_date, entry.end_time.time()),
                    location=entry.location,
                    department=entry.department
                )
                
                # Assign the staff member to the shift
                shift.assign_staff(entry.staff_id)
                
                # Add the shift
                shift_id = self.add_shift(shift)
                shift_ids.append(shift_id)
                
                # Update the entry with the generated shift ID
                entry.add_generated_shift_id(shift_id)
            
            current_date += timedelta(days=1)
        
        return shift_ids

    # Leave Management
    def add_leave(self, leave: Leave) -> str:
        """
        Add a leave request.
        
        Args:
            leave: Leave object
            
        Returns:
            ID of the added leave request
        """
        self.leaves[leave.leave_id] = leave
        return leave.leave_id

    def get_leave(self, leave_id: str) -> Optional[Leave]:
        """
        Get a leave request by ID.
        
        Args:
            leave_id: ID of the leave request
            
        Returns:
            Leave object or None if not found
        """
        return self.leaves.get(leave_id)

    def get_leaves_by_staff(self, staff_id: str) -> List[Leave]:
        """
        Get leave requests by staff member.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            List of Leave objects
        """
        return [leave for leave in self.leaves.values() 
                if leave.staff_id == staff_id]

    def get_leaves_by_date_range(self, start_date: date, end_date: date) -> List[Leave]:
        """
        Get leave requests by date range.
        
        Args:
            start_date: Start date of the range
            end_date: End date of the range
            
        Returns:
            List of Leave objects
        """
        return [leave for leave in self.leaves.values() 
                if (leave.start_date <= end_date and leave.end_date >= start_date)]

    def get_leaves_by_status(self, status: LeaveStatus) -> List[Leave]:
        """
        Get leave requests by status.
        
        Args:
            status: Status of the leave requests
            
        Returns:
            List of Leave objects
        """
        return [leave for leave in self.leaves.values() 
                if leave.status == status]

    def update_leave_status(self, leave_id: str, status: LeaveStatus, 
                          approver_id: str = None, note: str = None) -> bool:
        """
        Update the status of a leave request.
        
        Args:
            leave_id: ID of the leave request
            status: New status
            approver_id: ID of the approver
            note: Note about the status change
            
        Returns:
            True if successful, False otherwise
        """
        leave = self.get_leave(leave_id)
        if leave:
            leave.update_status(status, approver_id, note)
            return True
        return False

    def check_leave_conflicts(self, staff_id: str, start_date: date, 
                            end_date: date) -> List[Leave]:
        """
        Check for conflicting leave requests.
        
        Args:
            staff_id: ID of the staff member
            start_date: Start date of the leave
            end_date: End date of the leave
            
        Returns:
            List of conflicting Leave objects
        """
        conflicts = []
        staff_leaves = self.get_leaves_by_staff(staff_id)
        
        for leave in staff_leaves:
            if (leave.status in [LeaveStatus.APPROVED, LeaveStatus.PENDING] and
                leave.start_date <= end_date and leave.end_date >= start_date):
                conflicts.append(leave)
        
        return conflicts

    # Performance Review Management
    def add_performance_review(self, review: PerformanceReview) -> str:
        """
        Add a performance review.
        
        Args:
            review: PerformanceReview object
            
        Returns:
            ID of the added performance review
        """
        self.performance_reviews[review.review_id] = review
        return review.review_id

    def get_performance_review(self, review_id: str) -> Optional[PerformanceReview]:
        """
        Get a performance review by ID.
        
        Args:
            review_id: ID of the performance review
            
        Returns:
            PerformanceReview object or None if not found
        """
        return self.performance_reviews.get(review_id)

    def get_performance_reviews_by_staff(self, staff_id: str) -> List[PerformanceReview]:
        """
        Get performance reviews by staff member.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            List of PerformanceReview objects
        """
        return [review for review in self.performance_reviews.values() 
                if review.staff_id == staff_id]

    def get_performance_reviews_by_reviewer(self, reviewer_id: str) -> List[PerformanceReview]:
        """
        Get performance reviews by reviewer.
        
        Args:
            reviewer_id: ID of the reviewer
            
        Returns:
            List of PerformanceReview objects
        """
        return [review for review in self.performance_reviews.values() 
                if review.reviewer_id == reviewer_id]

    def get_performance_reviews_by_date_range(self, start_date: date, 
                                           end_date: date) -> List[PerformanceReview]:
        """
        Get performance reviews by date range.
        
        Args:
            start_date: Start date of the range
            end_date: End date of the range
            
        Returns:
            List of PerformanceReview objects
        """
        return [review for review in self.performance_reviews.values() 
                if start_date <= review.review_date <= end_date]

    def get_staff_average_rating(self, staff_id: str) -> float:
        """
        Calculate the average performance rating for a staff member.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            Average rating or 0.0 if no reviews found
        """
        reviews = self.get_performance_reviews_by_staff(staff_id)
        if not reviews:
            return 0.0
        
        total = sum(review.overall_rating for review in reviews if review.overall_rating is not None)
        count = sum(1 for review in reviews if review.overall_rating is not None)
        
        return total / count if count > 0 else 0.0

    # Training Management
    def add_training(self, training: Training) -> str:
        """
        Add a training record.
        
        Args:
            training: Training object
            
        Returns:
            ID of the added training record
        """
        self.trainings[training.training_id] = training
        return training.training_id

    def get_training(self, training_id: str) -> Optional[Training]:
        """
        Get a training record by ID.
        
        Args:
            training_id: ID of the training record
            
        Returns:
            Training object or None if not found
        """
        return self.trainings.get(training_id)

    def get_trainings_by_staff(self, staff_id: str) -> List[Training]:
        """
        Get training records by staff member.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            List of Training objects
        """
        return [training for training in self.trainings.values() 
                if training.staff_id == staff_id]

    def get_trainings_by_type(self, training_type: str) -> List[Training]:
        """
        Get training records by type.
        
        Args:
            training_type: Type of the training
            
        Returns:
            List of Training objects
        """
        return [training for training in self.trainings.values() 
                if training.training_type == training_type]

    def get_trainings_by_status(self, status: TrainingStatus) -> List[Training]:
        """
        Get training records by status.
        
        Args:
            status: Status of the training records
            
        Returns:
            List of Training objects
        """
        return [training for training in self.trainings.values() 
                if training.status == status]

    def get_expired_certifications(self, at_date: date = None) -> List[Training]:
        """
        Get expired certification trainings.
        
        Args:
            at_date: Date to check (defaults to today)
            
        Returns:
            List of expired Training objects
        """
        check_date = at_date or date.today()
        return [training for training in self.trainings.values() 
                if training.is_certification and training.is_expired(check_date)]

    def get_certifications_due_for_renewal(self, days_threshold: int = 30, 
                                         at_date: date = None) -> List[Training]:
        """
        Get certification trainings due for renewal.
        
        Args:
            days_threshold: Number of days before expiry to consider due for renewal
            at_date: Date to check from (defaults to today)
            
        Returns:
            List of Training objects due for renewal
        """
        check_date = at_date or date.today()
        return [training for training in self.trainings.values() 
                if training.is_certification and training.is_due_for_renewal(days_threshold, check_date)]

    def update_training_status(self, training_id: str, status: TrainingStatus) -> bool:
        """
        Update the status of a training record.
        
        Args:
            training_id: ID of the training record
            status: New status
            
        Returns:
            True if successful, False otherwise
        """
        training = self.get_training(training_id)
        if training:
            training.update_status(status)
            return True
        return False

    def complete_training(self, training_id: str, completion_date: date = None, 
                        score: float = None, passed: bool = None) -> bool:
        """
        Mark a training as completed.
        
        Args:
            training_id: ID of the training record
            completion_date: Date of completion
            score: Score achieved
            passed: Whether the training was passed
            
        Returns:
            True if successful, False otherwise
        """
        training = self.get_training(training_id)
        if training:
            training.complete_training(completion_date, score, passed)
            return True
        return False

    # Data Persistence
    def save_data(self) -> bool:
        """
        Save all data to files.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Save staff members
            staff_data = [staff.to_dict() for staff in self.staff_members.values()]
            with open(os.path.join(self.data_dir, "staff_members.json"), "w") as f:
                json.dump(staff_data, f, indent=2)
            
            # Save departments
            department_data = [dept.to_dict() for dept in self.departments.values()]
            with open(os.path.join(self.data_dir, "departments.json"), "w") as f:
                json.dump(department_data, f, indent=2)
            
            # Save shifts
            shift_data = [shift.to_dict() for shift in self.shifts.values()]
            with open(os.path.join(self.data_dir, "shifts.json"), "w") as f:
                json.dump(shift_data, f, indent=2)
            
            # Save schedules
            schedule_data = [schedule.to_dict() for schedule in self.schedules.values()]
            with open(os.path.join(self.data_dir, "schedules.json"), "w") as f:
                json.dump(schedule_data, f, indent=2)
            
            # Save leaves
            leave_data = [leave.to_dict() for leave in self.leaves.values()]
            with open(os.path.join(self.data_dir, "leaves.json"), "w") as f:
                json.dump(leave_data, f, indent=2)
            
            # Save performance reviews
            review_data = [review.to_dict() for review in self.performance_reviews.values()]
            with open(os.path.join(self.data_dir, "performance_reviews.json"), "w") as f:
                json.dump(review_data, f, indent=2)
            
            # Save trainings
            training_data = [training.to_dict() for training in self.trainings.values()]
            with open(os.path.join(self.data_dir, "trainings.json"), "w") as f:
                json.dump(training_data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving data: {e}")
            return False

    def load_data(self) -> bool:
        """
        Load all data from files.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load staff members
            staff_file = os.path.join(self.data_dir, "staff_members.json")
            if os.path.exists(staff_file):
                with open(staff_file, "r") as f:
                    staff_data = json.load(f)
                    for data in staff_data:
                        staff = StaffMember.from_dict(data)
                        self.staff_members[staff.staff_id] = staff
            
            # Load departments
            dept_file = os.path.join(self.data_dir, "departments.json")
            if os.path.exists(dept_file):
                with open(dept_file, "r") as f:
                    dept_data = json.load(f)
                    for data in dept_data:
                        dept = Department.from_dict(data)
                        self.departments[dept.code] = dept
            
            # Load shifts
            shift_file = os.path.join(self.data_dir, "shifts.json")
            if os.path.exists(shift_file):
                with open(shift_file, "r") as f:
                    shift_data = json.load(f)
                    for data in shift_data:
                        shift = Shift.from_dict(data)
                        self.shifts[shift.shift_id] = shift
            
            # Load schedules
            schedule_file = os.path.join(self.data_dir, "schedules.json")
            if os.path.exists(schedule_file):
                with open(schedule_file, "r") as f:
                    schedule_data = json.load(f)
                    for data in schedule_data:
                        schedule = Schedule.from_dict(data)
                        self.schedules[schedule.schedule_id] = schedule
            
            # Load leaves
            leave_file = os.path.join(self.data_dir, "leaves.json")
            if os.path.exists(leave_file):
                with open(leave_file, "r") as f:
                    leave_data = json.load(f)
                    for data in leave_data:
                        leave = Leave.from_dict(data)
                        self.leaves[leave.leave_id] = leave
            
            # Load performance reviews
            review_file = os.path.join(self.data_dir, "performance_reviews.json")
            if os.path.exists(review_file):
                with open(review_file, "r") as f:
                    review_data = json.load(f)
                    for data in review_data:
                        review = PerformanceReview.from_dict(data)
                        self.performance_reviews[review.review_id] = review
            
            # Load trainings
            training_file = os.path.join(self.data_dir, "trainings.json")
            if os.path.exists(training_file):
                with open(training_file, "r") as f:
                    training_data = json.load(f)
                    for data in training_data:
                        training = Training.from_dict(data)
                        self.trainings[training.training_id] = training
            
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False

    # Statistics and Reports
    def get_staff_count_by_role(self) -> Dict[str, int]:
        """
        Get the count of staff members by role.
        
        Returns:
            Dictionary mapping role names to counts
        """
        counts = {}
        for staff in self.staff_members.values():
            role_name = staff.role.value if staff.role else "Unknown"
            counts[role_name] = counts.get(role_name, 0) + 1
        return counts

    def get_staff_count_by_department(self) -> Dict[str, int]:
        """
        Get the count of staff members by department.
        
        Returns:
            Dictionary mapping department codes to counts
        """
        counts = {}
        for dept in self.departments.values():
            counts[dept.code] = len(dept.staff)
        return counts

    def get_leave_statistics(self, year: int = None) -> Dict[str, Any]:
        """
        Get leave statistics.
        
        Args:
            year: Year to filter by (defaults to current year)
            
        Returns:
            Dictionary with leave statistics
        """
        target_year = year or date.today().year
        start_date = date(target_year, 1, 1)
        end_date = date(target_year, 12, 31)
        
        leaves = self.get_leaves_by_date_range(start_date, end_date)
        
        # Count by type
        type_counts = {}
        for leave in leaves:
            leave_type = leave.leave_type.value if leave.leave_type else "Unknown"
            type_counts[leave_type] = type_counts.get(leave_type, 0) + 1
        
        # Count by status
        status_counts = {}
        for leave in leaves:
            status = leave.status.value if leave.status else "Unknown"
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Calculate average duration
        total_days = sum(leave.get_duration_days() for leave in leaves)
        avg_duration = total_days / len(leaves) if leaves else 0
        
        return {
            "total_leaves": len(leaves),
            "by_type": type_counts,
            "by_status": status_counts,
            "average_duration": avg_duration
        }

    def get_training_statistics(self, year: int = None) -> Dict[str, Any]:
        """
        Get training statistics.
        
        Args:
            year: Year to filter by (defaults to current year)
            
        Returns:
            Dictionary with training statistics
        """
        target_year = year or date.today().year
        start_date = date(target_year, 1, 1)
        end_date = date(target_year, 12, 31)
        
        # Filter trainings by year
        trainings = []
        for training in self.trainings.values():
            if (training.start_date and training.start_date.year == target_year) or \
               (training.end_date and training.end_date.year == target_year) or \
               (training.completion_date and training.completion_date.year == target_year):
                trainings.append(training)
        
        # Count by type
        type_counts = {}
        for training in trainings:
            type_counts[training.training_type] = type_counts.get(training.training_type, 0) + 1
        
        # Count by status
        status_counts = {}
        for training in trainings:
            status = training.status.value if training.status else "Unknown"
            status_counts[status] = status_counts.get(status, 0) + 1
        
        # Calculate completion rate
        completed = sum(1 for t in trainings if t.status == TrainingStatus.COMPLETED)
        completion_rate = (completed / len(trainings)) * 100 if trainings else 0
        
        # Calculate average score
        scores = [t.score for t in trainings if t.score is not None]
        avg_score = sum(scores) / len(scores) if scores else 0
        
        return {
            "total_trainings": len(trainings),
            "by_type": type_counts,
            "by_status": status_counts,
            "completion_rate": completion_rate,
            "average_score": avg_score
        }

    def get_performance_statistics(self, year: int = None) -> Dict[str, Any]:
        """
        Get performance review statistics.
        
        Args:
            year: Year to filter by (defaults to current year)
            
        Returns:
            Dictionary with performance statistics
        """
        target_year = year or date.today().year
        
        # Filter reviews by year
        reviews = []
        for review in self.performance_reviews.values():
            if review.review_date and review.review_date.year == target_year:
                reviews.append(review)
        
        # Calculate average overall rating
        ratings = [r.overall_rating for r in reviews if r.overall_rating is not None]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        
        # Count by rating category
        rating_counts = {}
        for review in reviews:
            if review.overall_rating is not None:
                # Round to nearest integer and categorize
                rounded = round(review.overall_rating)
                if rounded <= 1:
                    category = "Unsatisfactory"
                elif rounded == 2:
                    category = "Needs Improvement"
                elif rounded == 3:
                    category = "Meets Expectations"
                elif rounded == 4:
                    category = "Exceeds Expectations"
                else:
                    category = "Outstanding"
                
                rating_counts[category] = rating_counts.get(category, 0) + 1
        
        return {
            "total_reviews": len(reviews),
            "average_rating": avg_rating,
            "by_rating": rating_counts
        }

    def get_staffing_gaps(self, date_to_check: date = None) -> Dict[str, Any]:
        """
        Identify staffing gaps for a specific date.
        
        Args:
            date_to_check: Date to check (defaults to today)
            
        Returns:
            Dictionary with staffing gap information
        """
        check_date = date_to_check or date.today()
        
        # Get shifts for the date
        shifts = self.get_shifts_by_date(check_date)
        
        # Get leaves for the date
        leaves = [leave for leave in self.leaves.values() 
                 if leave.status == LeaveStatus.APPROVED and 
                 leave.start_date <= check_date <= leave.end_date]
        
        # Staff on leave
        staff_on_leave = {leave.staff_id for leave in leaves}
        
        # Analyze each shift
        gaps = []
        for shift in shifts:
            # Check if any assigned staff are on leave
            assigned_on_leave = [staff_id for staff_id in shift.assigned_staff 
                               if staff_id in staff_on_leave]
            
            # Calculate staffing gap
            required = shift.required_staff_count
            available = len(shift.assigned_staff) - len(assigned_on_leave)
            gap = required - available if required > available else 0
            
            if gap > 0 or assigned_on_leave:
                gaps.append({
                    "shift_id": shift.shift_id,
                    "shift_type": shift.shift_type.value if shift.shift_type else "Unknown",
                    "department": shift.department,
                    "required_staff": required,
                    "available_staff": available,
                    "gap": gap,
                    "staff_on_leave": assigned_on_leave
                })
        
        return {
            "date": check_date.isoformat(),
            "total_shifts": len(shifts),
            "shifts_with_gaps": len(gaps),
            "total_gap": sum(g["gap"] for g in gaps),
            "gap_details": gaps
        }