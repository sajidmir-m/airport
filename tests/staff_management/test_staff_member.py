import unittest
from datetime import date, datetime, timedelta
from src.staff_management.staff_member import StaffMember, StaffRole, StaffStatus


class TestStaffMember(unittest.TestCase):
    """Test cases for the StaffMember class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.staff = StaffMember("John Doe", StaffRole.SECURITY)
        self.staff.badge_number = "S001"
        self.staff.date_of_birth = date(1985, 5, 15)
        self.staff.gender = "Male"
        self.staff.hire_date = date(2020, 3, 1)
        self.staff.department = "SEC"
        self.staff.salary = 55000.0
        self.staff.contact_address = "123 Airport Road, City"
        self.staff.contact_phone = "555-1234"
        self.staff.contact_email = "john.doe@airport.com"

    def test_initialization(self):
        """Test staff member initialization."""
        self.assertEqual(self.staff.name, "John Doe")
        self.assertEqual(self.staff.role, StaffRole.SECURITY)
        self.assertEqual(self.staff.status, StaffStatus.ACTIVE)  # Default status
        self.assertEqual(self.staff.badge_number, "S001")
        self.assertEqual(self.staff.date_of_birth, date(1985, 5, 15))
        self.assertEqual(self.staff.gender, "Male")
        self.assertEqual(self.staff.hire_date, date(2020, 3, 1))
        self.assertEqual(self.staff.department, "SEC")
        self.assertEqual(self.staff.salary, 55000.0)
        self.assertEqual(self.staff.contact_address, "123 Airport Road, City")
        self.assertEqual(self.staff.contact_phone, "555-1234")
        self.assertEqual(self.staff.contact_email, "john.doe@airport.com")
        self.assertIsNotNone(self.staff.staff_id)  # Should generate a UUID

    def test_update_status(self):
        """Test updating staff status."""
        self.assertEqual(self.staff.status, StaffStatus.ACTIVE)
        
        # Update status
        self.staff.update_status(StaffStatus.ON_DUTY)
        self.assertEqual(self.staff.status, StaffStatus.ON_DUTY)
        
        # Check status history
        self.assertEqual(len(self.staff.status_history), 1)
        self.assertEqual(self.staff.status_history[0]["status"], StaffStatus.ON_DUTY)
        self.assertIn("timestamp", self.staff.status_history[0])

    def test_update_role(self):
        """Test updating staff role."""
        self.assertEqual(self.staff.role, StaffRole.SECURITY)
        
        # Update role
        self.staff.update_role(StaffRole.SUPERVISOR)
        self.assertEqual(self.staff.role, StaffRole.SUPERVISOR)
        
        # Check role history
        self.assertEqual(len(self.staff.role_history), 1)
        self.assertEqual(self.staff.role_history[0]["role"], StaffRole.SUPERVISOR)
        self.assertIn("timestamp", self.staff.role_history[0])

    def test_update_contact_info(self):
        """Test updating contact information."""
        # Update contact info
        self.staff.update_contact_info(
            address="456 Main Street, City",
            phone="555-5678",
            email="john.d@personal.com"
        )
        
        self.assertEqual(self.staff.contact_address, "456 Main Street, City")
        self.assertEqual(self.staff.contact_phone, "555-5678")
        self.assertEqual(self.staff.contact_email, "john.d@personal.com")

    def test_assign_to_department(self):
        """Test assigning staff to department."""
        self.assertEqual(self.staff.department, "SEC")
        
        # Assign to new department
        self.staff.assign_to_department("OPS")
        self.assertEqual(self.staff.department, "OPS")
        
        # Check department history
        self.assertEqual(len(self.staff.department_history), 1)
        self.assertEqual(self.staff.department_history[0]["department"], "OPS")
        self.assertIn("timestamp", self.staff.department_history[0])

    def test_add_emergency_contact(self):
        """Test adding emergency contact."""
        self.assertEqual(len(self.staff.emergency_contacts), 0)
        
        # Add emergency contact
        self.staff.add_emergency_contact(
            name="Jane Doe",
            relationship="Spouse",
            phone="555-4321",
            email="jane.doe@email.com"
        )
        
        self.assertEqual(len(self.staff.emergency_contacts), 1)
        contact = self.staff.emergency_contacts[0]
        self.assertEqual(contact["name"], "Jane Doe")
        self.assertEqual(contact["relationship"], "Spouse")
        self.assertEqual(contact["phone"], "555-4321")
        self.assertEqual(contact["email"], "jane.doe@email.com")

    def test_add_certification(self):
        """Test adding certification."""
        self.assertEqual(len(self.staff.certifications), 0)
        
        # Add certification
        today = date.today()
        expiry = today + timedelta(days=365)
        
        self.staff.add_certification(
            name="Security Screening",
            issuer="TSA",
            issue_date=today,
            expiry_date=expiry,
            certification_id="TSA-SS-123"
        )
        
        self.assertEqual(len(self.staff.certifications), 1)
        cert = self.staff.certifications[0]
        self.assertEqual(cert["name"], "Security Screening")
        self.assertEqual(cert["issuer"], "TSA")
        self.assertEqual(cert["issue_date"], today)
        self.assertEqual(cert["expiry_date"], expiry)
        self.assertEqual(cert["certification_id"], "TSA-SS-123")

    def test_add_skill(self):
        """Test adding skill."""
        self.assertEqual(len(self.staff.skills), 0)
        
        # Add skills
        self.staff.add_skill("X-ray Screening", level="Expert")
        self.staff.add_skill("Conflict Resolution", level="Intermediate")
        
        self.assertEqual(len(self.staff.skills), 2)
        self.assertEqual(self.staff.skills[0]["name"], "X-ray Screening")
        self.assertEqual(self.staff.skills[0]["level"], "Expert")
        self.assertEqual(self.staff.skills[1]["name"], "Conflict Resolution")
        self.assertEqual(self.staff.skills[1]["level"], "Intermediate")

    def test_add_language(self):
        """Test adding language."""
        self.assertEqual(len(self.staff.languages), 0)
        
        # Add languages
        self.staff.add_language("English", proficiency="Native")
        self.staff.add_language("Spanish", proficiency="Intermediate")
        
        self.assertEqual(len(self.staff.languages), 2)
        self.assertEqual(self.staff.languages[0]["language"], "English")
        self.assertEqual(self.staff.languages[0]["proficiency"], "Native")
        self.assertEqual(self.staff.languages[1]["language"], "Spanish")
        self.assertEqual(self.staff.languages[1]["proficiency"], "Intermediate")

    def test_add_education(self):
        """Test adding education."""
        self.assertEqual(len(self.staff.education), 0)
        
        # Add education
        self.staff.add_education(
            institution="State University",
            degree="Bachelor of Science",
            field="Criminal Justice",
            graduation_date=date(2015, 5, 15)
        )
        
        self.assertEqual(len(self.staff.education), 1)
        edu = self.staff.education[0]
        self.assertEqual(edu["institution"], "State University")
        self.assertEqual(edu["degree"], "Bachelor of Science")
        self.assertEqual(edu["field"], "Criminal Justice")
        self.assertEqual(edu["graduation_date"], date(2015, 5, 15))

    def test_add_work_history(self):
        """Test adding work history."""
        self.assertEqual(len(self.staff.work_history), 0)
        
        # Add work history
        self.staff.add_work_history(
            employer="City Police Department",
            position="Officer",
            start_date=date(2015, 6, 1),
            end_date=date(2020, 2, 28),
            description="Law enforcement duties"
        )
        
        self.assertEqual(len(self.staff.work_history), 1)
        work = self.staff.work_history[0]
        self.assertEqual(work["employer"], "City Police Department")
        self.assertEqual(work["position"], "Officer")
        self.assertEqual(work["start_date"], date(2015, 6, 1))
        self.assertEqual(work["end_date"], date(2020, 2, 28))
        self.assertEqual(work["description"], "Law enforcement duties")

    def test_add_performance_review(self):
        """Test adding performance review."""
        self.assertEqual(len(self.staff.performance_reviews), 0)
        
        # Add performance review
        self.staff.add_performance_review("PR001")
        self.staff.add_performance_review("PR002")
        
        self.assertEqual(len(self.staff.performance_reviews), 2)
        self.assertEqual(self.staff.performance_reviews[0], "PR001")
        self.assertEqual(self.staff.performance_reviews[1], "PR002")

    def test_add_training(self):
        """Test adding training."""
        self.assertEqual(len(self.staff.training), 0)
        
        # Add training
        self.staff.add_training("TR001")
        self.staff.add_training("TR002")
        
        self.assertEqual(len(self.staff.training), 2)
        self.assertEqual(self.staff.training[0], "TR001")
        self.assertEqual(self.staff.training[1], "TR002")

    def test_add_leave(self):
        """Test adding leave."""
        self.assertEqual(len(self.staff.leave), 0)
        
        # Add leave
        self.staff.add_leave("LV001")
        self.staff.add_leave("LV002")
        
        self.assertEqual(len(self.staff.leave), 2)
        self.assertEqual(self.staff.leave[0], "LV001")
        self.assertEqual(self.staff.leave[1], "LV002")

    def test_add_shift(self):
        """Test adding shift."""
        self.assertEqual(len(self.staff.shifts), 0)
        
        # Add shifts
        self.staff.add_shift("SH001")
        self.staff.add_shift("SH002")
        
        self.assertEqual(len(self.staff.shifts), 2)
        self.assertEqual(self.staff.shifts[0], "SH001")
        self.assertEqual(self.staff.shifts[1], "SH002")

    def test_add_document(self):
        """Test adding document."""
        self.assertEqual(len(self.staff.documents), 0)
        
        # Add document
        self.staff.add_document(
            name="Background Check",
            document_type="Verification",
            file_path="/documents/background_check.pdf",
            upload_date=date.today()
        )
        
        self.assertEqual(len(self.staff.documents), 1)
        doc = self.staff.documents[0]
        self.assertEqual(doc["name"], "Background Check")
        self.assertEqual(doc["document_type"], "Verification")
        self.assertEqual(doc["file_path"], "/documents/background_check.pdf")
        self.assertEqual(doc["upload_date"], date.today())

    def test_add_access_level(self):
        """Test adding access level."""
        self.assertEqual(len(self.staff.access_levels), 0)
        
        # Add access level
        self.staff.add_access_level(
            area="Security Checkpoint",
            level="Full Access",
            granted_date=date.today(),
            expiry_date=date.today() + timedelta(days=365)
        )
        
        self.assertEqual(len(self.staff.access_levels), 1)
        access = self.staff.access_levels[0]
        self.assertEqual(access["area"], "Security Checkpoint")
        self.assertEqual(access["level"], "Full Access")
        self.assertEqual(access["granted_date"], date.today())
        self.assertEqual(access["expiry_date"], date.today() + timedelta(days=365))

    def test_add_note(self):
        """Test adding note."""
        self.assertEqual(len(self.staff.notes), 0)
        
        # Add note
        self.staff.add_note("Completed initial training successfully")
        
        self.assertEqual(len(self.staff.notes), 1)
        note = self.staff.notes[0]
        self.assertEqual(note["text"], "Completed initial training successfully")
        self.assertIn("timestamp", note)

    def test_start_shift(self):
        """Test starting shift."""
        self.assertEqual(self.staff.status, StaffStatus.ACTIVE)
        
        # Start shift
        self.staff.start_shift()
        self.assertEqual(self.staff.status, StaffStatus.ON_DUTY)
        self.assertIsNotNone(self.staff.current_shift_start)
        self.assertIsNone(self.staff.current_shift_end)

    def test_end_shift(self):
        """Test ending shift."""
        # Start shift first
        self.staff.start_shift()
        self.assertEqual(self.staff.status, StaffStatus.ON_DUTY)
        
        # End shift
        self.staff.end_shift()
        self.assertEqual(self.staff.status, StaffStatus.ACTIVE)
        self.assertIsNone(self.staff.current_shift_start)
        self.assertIsNone(self.staff.current_shift_end)
        
        # Check shift history
        self.assertEqual(len(self.staff.shift_history), 1)
        shift = self.staff.shift_history[0]
        self.assertIn("start_time", shift)
        self.assertIn("end_time", shift)

    def test_start_break(self):
        """Test starting break."""
        # Start shift first
        self.staff.start_shift()
        
        # Start break
        self.staff.start_break("Lunch")
        self.assertEqual(self.staff.status, StaffStatus.ON_BREAK)
        self.assertIsNotNone(self.staff.current_break_start)
        self.assertIsNone(self.staff.current_break_end)
        self.assertEqual(self.staff.current_break_type, "Lunch")

    def test_end_break(self):
        """Test ending break."""
        # Start shift and break first
        self.staff.start_shift()
        self.staff.start_break("Lunch")
        
        # End break
        self.staff.end_break()
        self.assertEqual(self.staff.status, StaffStatus.ON_DUTY)
        self.assertIsNone(self.staff.current_break_start)
        self.assertIsNone(self.staff.current_break_end)
        self.assertIsNone(self.staff.current_break_type)
        
        # Check break history
        self.assertEqual(len(self.staff.break_history), 1)
        break_record = self.staff.break_history[0]
        self.assertEqual(break_record["break_type"], "Lunch")
        self.assertIn("start_time", break_record)
        self.assertIn("end_time", break_record)

    def test_to_dict(self):
        """Test converting staff member to dictionary."""
        # Add some data to the staff member
        self.staff.add_emergency_contact(
            name="Jane Doe",
            relationship="Spouse",
            phone="555-4321",
            email="jane.doe@email.com"
        )
        self.staff.add_skill("X-ray Screening", level="Expert")
        self.staff.add_note("Completed initial training successfully")
        
        # Convert to dictionary
        staff_dict = self.staff.to_dict()
        
        # Check dictionary contents
        self.assertEqual(staff_dict["name"], "John Doe")
        self.assertEqual(staff_dict["role"], StaffRole.SECURITY.name)
        self.assertEqual(staff_dict["status"], StaffStatus.ACTIVE.name)
        self.assertEqual(staff_dict["badge_number"], "S001")
        self.assertEqual(staff_dict["department"], "SEC")
        self.assertEqual(len(staff_dict["emergency_contacts"]), 1)
        self.assertEqual(len(staff_dict["skills"]), 1)
        self.assertEqual(len(staff_dict["notes"]), 1)

    def test_from_dict(self):
        """Test creating staff member from dictionary."""
        # Create a staff dictionary
        staff_dict = {
            "staff_id": "12345678-1234-5678-1234-567812345678",
            "name": "Jane Smith",
            "role": "PILOT",
            "status": "ACTIVE",
            "badge_number": "P001",
            "date_of_birth": "1990-08-20",
            "gender": "Female",
            "hire_date": "2019-05-15",
            "department": "FLT",
            "salary": 85000.0,
            "benefits": {"health_insurance": True, "retirement_plan": True},
            "contact_address": "789 Sky Lane, City",
            "contact_phone": "555-9876",
            "contact_email": "jane.smith@airport.com",
            "emergency_contacts": [
                {
                    "name": "John Smith",
                    "relationship": "Spouse",
                    "phone": "555-8765",
                    "email": "john.smith@email.com"
                }
            ],
            "certifications": [
                {
                    "name": "Commercial Pilot License",
                    "issuer": "FAA",
                    "issue_date": "2015-06-10",
                    "expiry_date": "2025-06-10",
                    "certification_id": "CPL-123456"
                }
            ],
            "skills": [
                {"name": "Aircraft Type A", "level": "Expert"},
                {"name": "Aircraft Type B", "level": "Intermediate"}
            ],
            "notes": [
                {"timestamp": "2023-01-15T10:30:00", "text": "Completed annual review"}
            ]
        }
        
        # Create staff member from dictionary
        staff = StaffMember.from_dict(staff_dict)
        
        # Check staff attributes
        self.assertEqual(staff.staff_id, "12345678-1234-5678-1234-567812345678")
        self.assertEqual(staff.name, "Jane Smith")
        self.assertEqual(staff.role, StaffRole.PILOT)
        self.assertEqual(staff.status, StaffStatus.ACTIVE)
        self.assertEqual(staff.badge_number, "P001")
        self.assertEqual(staff.date_of_birth, date(1990, 8, 20))
        self.assertEqual(staff.gender, "Female")
        self.assertEqual(staff.hire_date, date(2019, 5, 15))
        self.assertEqual(staff.department, "FLT")
        self.assertEqual(staff.salary, 85000.0)
        self.assertTrue(staff.benefits["health_insurance"])
        self.assertEqual(staff.contact_address, "789 Sky Lane, City")
        self.assertEqual(staff.contact_phone, "555-9876")
        self.assertEqual(staff.contact_email, "jane.smith@airport.com")
        
        # Check collections
        self.assertEqual(len(staff.emergency_contacts), 1)
        self.assertEqual(staff.emergency_contacts[0]["name"], "John Smith")
        
        self.assertEqual(len(staff.certifications), 1)
        self.assertEqual(staff.certifications[0]["name"], "Commercial Pilot License")
        
        self.assertEqual(len(staff.skills), 2)
        self.assertEqual(staff.skills[0]["name"], "Aircraft Type A")
        self.assertEqual(staff.skills[1]["name"], "Aircraft Type B")
        
        self.assertEqual(len(staff.notes), 1)
        self.assertEqual(staff.notes[0]["text"], "Completed annual review")


if __name__ == "__main__":
    unittest.main()