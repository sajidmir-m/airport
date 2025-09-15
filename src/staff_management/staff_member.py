from enum import Enum, auto
from datetime import datetime, date
from typing import Dict, List, Optional, Any
import uuid


class StaffRole(Enum):
    """Enum representing different staff roles in the airport."""
    MANAGER = "Manager"
    SUPERVISOR = "Supervisor"
    AGENT = "Agent"
    SECURITY = "Security"
    MAINTENANCE = "Maintenance"
    BAGGAGE_HANDLER = "Baggage Handler"
    CUSTOMER_SERVICE = "Customer Service"
    GATE_AGENT = "Gate Agent"
    RAMP_AGENT = "Ramp Agent"
    PILOT = "Pilot"
    FLIGHT_ATTENDANT = "Flight Attendant"
    AIR_TRAFFIC_CONTROLLER = "Air Traffic Controller"
    ADMIN = "Administrative"
    IT_SUPPORT = "IT Support"
    JANITOR = "Janitor"
    RETAIL = "Retail"
    FOOD_SERVICE = "Food Service"
    CUSTOMS = "Customs Officer"
    IMMIGRATION = "Immigration Officer"


class StaffStatus(Enum):
    """Enum representing different staff statuses."""
    ACTIVE = "Active"
    ON_LEAVE = "On Leave"
    SUSPENDED = "Suspended"
    TERMINATED = "Terminated"
    TRAINING = "In Training"
    ON_DUTY = "On Duty"
    OFF_DUTY = "Off Duty"
    ON_BREAK = "On Break"
    SICK = "Sick"
    VACATION = "Vacation"


class StaffMember:
    """Class representing an airport staff member."""

    def __init__(self, first_name: str, last_name: str, employee_id: str = None,
                 role: StaffRole = None, department_id: str = None,
                 email: str = None, phone: str = None, status: StaffStatus = StaffStatus.ACTIVE):
        """
        Initialize a new staff member.
        
        Args:
            first_name: First name of the staff member
            last_name: Last name of the staff member
            employee_id: Unique employee ID (generated if not provided)
            role: Staff role (from StaffRole enum)
            department_id: ID of the department the staff member belongs to
            email: Email address of the staff member
            phone: Phone number of the staff member
            status: Current status of the staff member (from StaffStatus enum)
        """
        self.staff_id = str(uuid.uuid4())
        self.first_name = first_name
        self.last_name = last_name
        self.employee_id = employee_id if employee_id else f"EMP-{str(uuid.uuid4())[:8]}"
        self.role = role
        self.department_id = department_id
        self.email = email
        self.phone = phone
        self.status = status
        self.hire_date = datetime.now()
        self.address = {}
        self.emergency_contacts = []
        self.certifications = []
        self.skills = []
        self.languages = []
        self.education = []
        self.work_history = []
        self.performance_reviews = []
        self.training_history = []
        self.leave_history = []
        self.shift_history = []
        self.current_shift = None
        self.notes = []
        self.salary_info = {}
        self.benefits = {}
        self.documents = []
        self.access_levels = []

    def update_status(self, status: StaffStatus, reason: str = None) -> None:
        """
        Update the staff member's status.
        
        Args:
            status: New status from StaffStatus enum
            reason: Reason for the status change
        """
        old_status = self.status
        self.status = status
        timestamp = datetime.now()
        
        status_change = {
            "timestamp": timestamp,
            "old_status": old_status,
            "new_status": status,
            "reason": reason
        }
        
        if not hasattr(self, "status_history"):
            self.status_history = []
        
        self.status_history.append(status_change)
        
        # Add a note about the status change
        if reason:
            self.add_note(f"Status changed from {old_status.value} to {status.value}: {reason}")
        else:
            self.add_note(f"Status changed from {old_status.value} to {status.value}")

    def assign_to_department(self, department_id: str) -> None:
        """
        Assign the staff member to a department.
        
        Args:
            department_id: ID of the department
        """
        old_department = self.department_id
        self.department_id = department_id
        self.add_note(f"Assigned from department {old_department} to {department_id}")

    def update_role(self, role: StaffRole, reason: str = None) -> None:
        """
        Update the staff member's role.
        
        Args:
            role: New role from StaffRole enum
            reason: Reason for the role change
        """
        old_role = self.role
        self.role = role
        timestamp = datetime.now()
        
        role_change = {
            "timestamp": timestamp,
            "old_role": old_role,
            "new_role": role,
            "reason": reason
        }
        
        if not hasattr(self, "role_history"):
            self.role_history = []
        
        self.role_history.append(role_change)
        
        # Add a note about the role change
        if reason:
            self.add_note(f"Role changed from {old_role.value if old_role else 'None'} to {role.value}: {reason}")
        else:
            self.add_note(f"Role changed from {old_role.value if old_role else 'None'} to {role.value}")

    def update_contact_info(self, email: str = None, phone: str = None, address: Dict = None) -> None:
        """
        Update the staff member's contact information.
        
        Args:
            email: New email address
            phone: New phone number
            address: New address as a dictionary
        """
        if email:
            self.email = email
        if phone:
            self.phone = phone
        if address:
            self.address = address

    def add_emergency_contact(self, name: str, relationship: str, phone: str, email: str = None) -> None:
        """
        Add an emergency contact for the staff member.
        
        Args:
            name: Name of the emergency contact
            relationship: Relationship to the staff member
            phone: Phone number of the emergency contact
            email: Email address of the emergency contact
        """
        contact = {
            "name": name,
            "relationship": relationship,
            "phone": phone,
            "email": email,
            "added_date": datetime.now()
        }
        self.emergency_contacts.append(contact)

    def add_certification(self, name: str, issuing_authority: str, issue_date: datetime, 
                         expiry_date: datetime = None, certification_id: str = None) -> None:
        """
        Add a certification for the staff member.
        
        Args:
            name: Name of the certification
            issuing_authority: Authority that issued the certification
            issue_date: Date the certification was issued
            expiry_date: Date the certification expires
            certification_id: Unique ID of the certification
        """
        certification = {
            "name": name,
            "issuing_authority": issuing_authority,
            "issue_date": issue_date,
            "expiry_date": expiry_date,
            "certification_id": certification_id,
            "added_date": datetime.now()
        }
        self.certifications.append(certification)

    def add_skill(self, skill: str, proficiency_level: str = None) -> None:
        """
        Add a skill for the staff member.
        
        Args:
            skill: Name of the skill
            proficiency_level: Proficiency level (e.g., "Beginner", "Intermediate", "Advanced")
        """
        skill_entry = {
            "skill": skill,
            "proficiency_level": proficiency_level,
            "added_date": datetime.now()
        }
        self.skills.append(skill_entry)

    def add_language(self, language: str, proficiency_level: str = None) -> None:
        """
        Add a language skill for the staff member.
        
        Args:
            language: Name of the language
            proficiency_level: Proficiency level (e.g., "Basic", "Intermediate", "Fluent", "Native")
        """
        language_entry = {
            "language": language,
            "proficiency_level": proficiency_level,
            "added_date": datetime.now()
        }
        self.languages.append(language_entry)

    def add_education(self, institution: str, degree: str, field_of_study: str, 
                     start_date: date, end_date: date = None, completed: bool = True) -> None:
        """
        Add education information for the staff member.
        
        Args:
            institution: Name of the educational institution
            degree: Type of degree (e.g., "Bachelor's", "Master's")
            field_of_study: Field of study
            start_date: Start date of education
            end_date: End date of education
            completed: Whether the education was completed
        """
        education_entry = {
            "institution": institution,
            "degree": degree,
            "field_of_study": field_of_study,
            "start_date": start_date,
            "end_date": end_date,
            "completed": completed,
            "added_date": datetime.now()
        }
        self.education.append(education_entry)

    def add_work_history(self, company: str, position: str, start_date: date, 
                        end_date: date = None, responsibilities: List[str] = None) -> None:
        """
        Add work history information for the staff member.
        
        Args:
            company: Name of the company
            position: Position held
            start_date: Start date of employment
            end_date: End date of employment
            responsibilities: List of responsibilities
        """
        work_entry = {
            "company": company,
            "position": position,
            "start_date": start_date,
            "end_date": end_date,
            "responsibilities": responsibilities or [],
            "added_date": datetime.now()
        }
        self.work_history.append(work_entry)

    def add_performance_review(self, review_id: str, date: datetime, reviewer_id: str, 
                              rating: float, comments: str = None) -> None:
        """
        Add a performance review for the staff member.
        
        Args:
            review_id: Unique ID of the review
            date: Date of the review
            reviewer_id: ID of the reviewer
            rating: Performance rating (e.g., 1-5)
            comments: Comments on the performance
        """
        review = {
            "review_id": review_id,
            "date": date,
            "reviewer_id": reviewer_id,
            "rating": rating,
            "comments": comments,
            "added_date": datetime.now()
        }
        self.performance_reviews.append(review)

    def add_training(self, training_id: str, name: str, description: str = None, 
                    start_date: datetime = None, end_date: datetime = None, 
                    status: str = None, completion_date: datetime = None) -> None:
        """
        Add a training record for the staff member.
        
        Args:
            training_id: Unique ID of the training
            name: Name of the training
            description: Description of the training
            start_date: Start date of the training
            end_date: Expected end date of the training
            status: Status of the training (e.g., "Scheduled", "In Progress", "Completed")
            completion_date: Actual completion date of the training
        """
        training = {
            "training_id": training_id,
            "name": name,
            "description": description,
            "start_date": start_date,
            "end_date": end_date,
            "status": status,
            "completion_date": completion_date,
            "added_date": datetime.now()
        }
        self.training_history.append(training)

    def add_leave(self, leave_id: str, leave_type: str, start_date: date, end_date: date, 
                 status: str = "Pending", reason: str = None) -> None:
        """
        Add a leave record for the staff member.
        
        Args:
            leave_id: Unique ID of the leave
            leave_type: Type of leave (e.g., "Vacation", "Sick", "Personal")
            start_date: Start date of the leave
            end_date: End date of the leave
            status: Status of the leave (e.g., "Pending", "Approved", "Rejected")
            reason: Reason for the leave
        """
        leave = {
            "leave_id": leave_id,
            "leave_type": leave_type,
            "start_date": start_date,
            "end_date": end_date,
            "status": status,
            "reason": reason,
            "added_date": datetime.now()
        }
        self.leave_history.append(leave)

    def add_shift(self, shift_id: str, shift_type: str, start_time: datetime, end_time: datetime, 
                 location: str = None, notes: str = None) -> None:
        """
        Add a shift record for the staff member.
        
        Args:
            shift_id: Unique ID of the shift
            shift_type: Type of shift (e.g., "Morning", "Afternoon", "Night")
            start_time: Start time of the shift
            end_time: End time of the shift
            location: Location of the shift
            notes: Additional notes about the shift
        """
        shift = {
            "shift_id": shift_id,
            "shift_type": shift_type,
            "start_time": start_time,
            "end_time": end_time,
            "location": location,
            "notes": notes,
            "added_date": datetime.now()
        }
        self.shift_history.append(shift)

    def start_shift(self, shift_id: str, shift_type: str, start_time: datetime, 
                   end_time: datetime, location: str = None) -> None:
        """
        Start a new shift for the staff member.
        
        Args:
            shift_id: Unique ID of the shift
            shift_type: Type of shift (e.g., "Morning", "Afternoon", "Night")
            start_time: Start time of the shift
            end_time: Expected end time of the shift
            location: Location of the shift
        """
        if self.current_shift:
            self.end_shift()
        
        self.current_shift = {
            "shift_id": shift_id,
            "shift_type": shift_type,
            "start_time": start_time,
            "end_time": end_time,
            "actual_start": datetime.now(),
            "actual_end": None,
            "location": location,
            "breaks": []
        }
        
        self.update_status(StaffStatus.ON_DUTY, f"Started {shift_type} shift")

    def end_shift(self) -> None:
        """
        End the current shift for the staff member.
        """
        if self.current_shift:
            self.current_shift["actual_end"] = datetime.now()
            self.shift_history.append(self.current_shift)
            self.current_shift = None
            self.update_status(StaffStatus.OFF_DUTY, "Ended shift")

    def start_break(self, break_type: str = "Regular", duration_minutes: int = 15) -> None:
        """
        Start a break during the current shift.
        
        Args:
            break_type: Type of break (e.g., "Regular", "Lunch")
            duration_minutes: Expected duration of the break in minutes
        """
        if self.current_shift:
            break_entry = {
                "break_type": break_type,
                "start_time": datetime.now(),
                "end_time": None,
                "expected_duration_minutes": duration_minutes
            }
            self.current_shift["breaks"].append(break_entry)
            self.update_status(StaffStatus.ON_BREAK, f"Started {break_type} break")

    def end_break(self) -> None:
        """
        End the current break and return to duty.
        """
        if self.current_shift and self.status == StaffStatus.ON_BREAK:
            current_breaks = self.current_shift["breaks"]
            if current_breaks and current_breaks[-1]["end_time"] is None:
                current_breaks[-1]["end_time"] = datetime.now()
                start_time = current_breaks[-1]["start_time"]
                duration = (datetime.now() - start_time).total_seconds() / 60
                current_breaks[-1]["actual_duration_minutes"] = duration
            
            self.update_status(StaffStatus.ON_DUTY, "Returned from break")

    def update_salary_info(self, salary: float, currency: str = "USD", 
                          effective_date: date = None, salary_type: str = "Annual") -> None:
        """
        Update the staff member's salary information.
        
        Args:
            salary: Salary amount
            currency: Currency of the salary
            effective_date: Date when the salary becomes effective
            salary_type: Type of salary (e.g., "Annual", "Monthly", "Hourly")
        """
        if not effective_date:
            effective_date = date.today()
        
        old_salary = self.salary_info.copy() if self.salary_info else None
        
        self.salary_info = {
            "amount": salary,
            "currency": currency,
            "effective_date": effective_date,
            "salary_type": salary_type,
            "updated_date": datetime.now()
        }
        
        if not hasattr(self, "salary_history"):
            self.salary_history = []
        
        if old_salary:
            self.salary_history.append(old_salary)

    def update_benefits(self, benefits: Dict[str, Any]) -> None:
        """
        Update the staff member's benefits information.
        
        Args:
            benefits: Dictionary of benefits information
        """
        old_benefits = self.benefits.copy() if self.benefits else {}
        
        self.benefits = benefits
        self.benefits["updated_date"] = datetime.now()
        
        if not hasattr(self, "benefits_history"):
            self.benefits_history = []
        
        if old_benefits:
            self.benefits_history.append(old_benefits)

    def add_document(self, document_type: str, document_id: str, issue_date: date, 
                    expiry_date: date = None, issuing_authority: str = None, 
                    document_path: str = None) -> None:
        """
        Add a document for the staff member.
        
        Args:
            document_type: Type of document (e.g., "Passport", "ID Card", "License")
            document_id: ID of the document
            issue_date: Issue date of the document
            expiry_date: Expiry date of the document
            issuing_authority: Authority that issued the document
            document_path: Path to the document file
        """
        document = {
            "document_type": document_type,
            "document_id": document_id,
            "issue_date": issue_date,
            "expiry_date": expiry_date,
            "issuing_authority": issuing_authority,
            "document_path": document_path,
            "added_date": datetime.now()
        }
        self.documents.append(document)

    def add_access_level(self, area: str, access_level: str, 
                        granted_date: datetime = None, expiry_date: datetime = None, 
                        granted_by: str = None) -> None:
        """
        Add an access level for the staff member.
        
        Args:
            area: Area for which access is granted
            access_level: Level of access (e.g., "Full", "Limited", "Visitor")
            granted_date: Date when access was granted
            expiry_date: Date when access expires
            granted_by: ID of the person who granted the access
        """
        if not granted_date:
            granted_date = datetime.now()
        
        access = {
            "area": area,
            "access_level": access_level,
            "granted_date": granted_date,
            "expiry_date": expiry_date,
            "granted_by": granted_by,
            "added_date": datetime.now()
        }
        self.access_levels.append(access)

    def add_note(self, note: str, author: str = "System") -> None:
        """
        Add a note about the staff member.
        
        Args:
            note: Note text
            author: Author of the note
        """
        note_entry = {
            "note": note,
            "author": author,
            "timestamp": datetime.now()
        }
        self.notes.append(note_entry)

    def get_years_of_service(self) -> float:
        """
        Calculate the staff member's years of service.
        
        Returns:
            Number of years of service
        """
        if not self.hire_date:
            return 0
        
        delta = datetime.now() - self.hire_date
        return delta.days / 365.25

    def get_average_performance_rating(self) -> Optional[float]:
        """
        Calculate the staff member's average performance rating.
        
        Returns:
            Average performance rating or None if no reviews exist
        """
        if not self.performance_reviews:
            return None
        
        total_rating = sum(review["rating"] for review in self.performance_reviews)
        return total_rating / len(self.performance_reviews)

    def get_expired_certifications(self) -> List[Dict]:
        """
        Get a list of expired certifications.
        
        Returns:
            List of expired certification dictionaries
        """
        now = datetime.now()
        return [cert for cert in self.certifications 
                if cert.get("expiry_date") and cert["expiry_date"] < now]

    def get_upcoming_shifts(self, days: int = 7) -> List[Dict]:
        """
        Get a list of upcoming shifts within the specified number of days.
        
        Args:
            days: Number of days to look ahead
            
        Returns:
            List of upcoming shift dictionaries
        """
        now = datetime.now()
        cutoff = now + datetime.timedelta(days=days)
        
        return [shift for shift in self.shift_history 
                if shift.get("start_time") and now <= shift["start_time"] <= cutoff]

    def to_dict(self) -> Dict:
        """
        Convert the staff member object to a dictionary.
        
        Returns:
            Dictionary representation of the staff member
        """
        return {
            "staff_id": self.staff_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "employee_id": self.employee_id,
            "role": self.role.value if self.role else None,
            "department_id": self.department_id,
            "email": self.email,
            "phone": self.phone,
            "status": self.status.value if self.status else None,
            "hire_date": self.hire_date.isoformat() if self.hire_date else None,
            "address": self.address,
            "emergency_contacts": self.emergency_contacts,
            "certifications": self.certifications,
            "skills": self.skills,
            "languages": self.languages,
            "education": [{
                **edu,
                "start_date": edu["start_date"].isoformat() if edu.get("start_date") else None,
                "end_date": edu["end_date"].isoformat() if edu.get("end_date") else None,
                "added_date": edu["added_date"].isoformat() if edu.get("added_date") else None
            } for edu in self.education],
            "work_history": [{
                **work,
                "start_date": work["start_date"].isoformat() if work.get("start_date") else None,
                "end_date": work["end_date"].isoformat() if work.get("end_date") else None,
                "added_date": work["added_date"].isoformat() if work.get("added_date") else None
            } for work in self.work_history],
            "performance_reviews": self.performance_reviews,
            "training_history": self.training_history,
            "leave_history": self.leave_history,
            "shift_history": self.shift_history,
            "current_shift": self.current_shift,
            "notes": [{
                **note,
                "timestamp": note["timestamp"].isoformat() if note.get("timestamp") else None
            } for note in self.notes],
            "salary_info": {
                **self.salary_info,
                "effective_date": self.salary_info.get("effective_date").isoformat() if self.salary_info.get("effective_date") else None,
                "updated_date": self.salary_info.get("updated_date").isoformat() if self.salary_info.get("updated_date") else None
            } if self.salary_info else None,
            "benefits": self.benefits,
            "documents": [{
                **doc,
                "issue_date": doc["issue_date"].isoformat() if doc.get("issue_date") else None,
                "expiry_date": doc["expiry_date"].isoformat() if doc.get("expiry_date") else None,
                "added_date": doc["added_date"].isoformat() if doc.get("added_date") else None
            } for doc in self.documents],
            "access_levels": [{
                **access,
                "granted_date": access["granted_date"].isoformat() if access.get("granted_date") else None,
                "expiry_date": access["expiry_date"].isoformat() if access.get("expiry_date") else None,
                "added_date": access["added_date"].isoformat() if access.get("added_date") else None
            } for access in self.access_levels]
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'StaffMember':
        """
        Create a staff member object from a dictionary.
        
        Args:
            data: Dictionary representation of a staff member
            
        Returns:
            StaffMember object
        """
        staff = cls(
            first_name=data["first_name"],
            last_name=data["last_name"],
            employee_id=data["employee_id"],
            role=StaffRole(data["role"]) if data.get("role") else None,
            department_id=data.get("department_id"),
            email=data.get("email"),
            phone=data.get("phone"),
            status=StaffStatus(data["status"]) if data.get("status") else StaffStatus.ACTIVE
        )
        
        staff.staff_id = data["staff_id"]
        staff.hire_date = datetime.fromisoformat(data["hire_date"]) if data.get("hire_date") else None
        staff.address = data.get("address", {})
        staff.emergency_contacts = data.get("emergency_contacts", [])
        staff.certifications = data.get("certifications", [])
        staff.skills = data.get("skills", [])
        staff.languages = data.get("languages", [])
        
        # Handle complex nested structures with date conversions
        staff.education = data.get("education", [])
        staff.work_history = data.get("work_history", [])
        staff.performance_reviews = data.get("performance_reviews", [])
        staff.training_history = data.get("training_history", [])
        staff.leave_history = data.get("leave_history", [])
        staff.shift_history = data.get("shift_history", [])
        staff.current_shift = data.get("current_shift")
        staff.notes = data.get("notes", [])
        staff.salary_info = data.get("salary_info", {})
        staff.benefits = data.get("benefits", {})
        staff.documents = data.get("documents", [])
        staff.access_levels = data.get("access_levels", [])
        
        return staff