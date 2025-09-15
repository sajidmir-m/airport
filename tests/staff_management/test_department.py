import unittest
from datetime import datetime
from src.staff_management.department import Department


class TestDepartment(unittest.TestCase):
    """Test cases for the Department class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.dept = Department("Operations", "OPS")
        self.dept.description = "Airport operations department"
        self.dept.creation_date = datetime(2023, 1, 1)
        self.dept.location = "Terminal 1, 2nd Floor"
        self.dept.budget = 1000000.0

    def test_initialization(self):
        """Test department initialization."""
        self.assertEqual(self.dept.name, "Operations")
        self.assertEqual(self.dept.code, "OPS")
        self.assertEqual(self.dept.description, "Airport operations department")
        self.assertEqual(self.dept.creation_date, datetime(2023, 1, 1))
        self.assertEqual(self.dept.location, "Terminal 1, 2nd Floor")
        self.assertEqual(self.dept.budget, 1000000.0)
        self.assertIsNone(self.dept.manager_id)
        self.assertIsNone(self.dept.parent_department)
        self.assertEqual(len(self.dept.staff), 0)
        self.assertEqual(len(self.dept.sub_departments), 0)
        self.assertEqual(len(self.dept.notes), 0)

    def test_add_remove_staff(self):
        """Test adding and removing staff from department."""
        # Add staff
        self.dept.add_staff("staff1")
        self.dept.add_staff("staff2")
        self.assertEqual(len(self.dept.staff), 2)
        self.assertIn("staff1", self.dept.staff)
        self.assertIn("staff2", self.dept.staff)

        # Try to add duplicate staff
        self.dept.add_staff("staff1")
        self.assertEqual(len(self.dept.staff), 2)  # Should not add duplicate

        # Remove staff
        self.dept.remove_staff("staff1")
        self.assertEqual(len(self.dept.staff), 1)
        self.assertNotIn("staff1", self.dept.staff)
        self.assertIn("staff2", self.dept.staff)

        # Try to remove non-existent staff
        self.dept.remove_staff("staff3")
        self.assertEqual(len(self.dept.staff), 1)  # Should not change

    def test_set_manager(self):
        """Test setting department manager."""
        self.assertIsNone(self.dept.manager_id)
        
        # Set manager
        self.dept.set_manager("manager1")
        self.assertEqual(self.dept.manager_id, "manager1")
        
        # Change manager
        self.dept.set_manager("manager2")
        self.assertEqual(self.dept.manager_id, "manager2")

    def test_add_remove_sub_department(self):
        """Test adding and removing sub-departments."""
        # Create sub-departments
        sub_dept1 = Department("Ground Operations", "GND")
        sub_dept2 = Department("Air Operations", "AIR")
        
        # Add sub-departments
        self.dept.add_sub_department(sub_dept1)
        self.dept.add_sub_department(sub_dept2)
        self.assertEqual(len(self.dept.sub_departments), 2)
        self.assertIn(sub_dept1.code, self.dept.sub_departments)
        self.assertIn(sub_dept2.code, self.dept.sub_departments)
        
        # Try to add duplicate sub-department
        self.dept.add_sub_department(sub_dept1)
        self.assertEqual(len(self.dept.sub_departments), 2)  # Should not add duplicate
        
        # Remove sub-department
        self.dept.remove_sub_department(sub_dept1.code)
        self.assertEqual(len(self.dept.sub_departments), 1)
        self.assertNotIn(sub_dept1.code, self.dept.sub_departments)
        self.assertIn(sub_dept2.code, self.dept.sub_departments)
        
        # Try to remove non-existent sub-department
        self.dept.remove_sub_department("NON")
        self.assertEqual(len(self.dept.sub_departments), 1)  # Should not change

    def test_set_location(self):
        """Test setting department location."""
        # Change location
        self.dept.set_location("Terminal 2, 1st Floor")
        self.assertEqual(self.dept.location, "Terminal 2, 1st Floor")

    def test_set_budget(self):
        """Test setting department budget."""
        # Change budget
        self.dept.set_budget(1500000.0)
        self.assertEqual(self.dept.budget, 1500000.0)
        
        # Test with invalid budget
        with self.assertRaises(ValueError):
            self.dept.set_budget(-1000.0)

    def test_add_note(self):
        """Test adding notes to department."""
        # Add notes
        self.dept.add_note("Initial setup complete")
        self.dept.add_note("Budget approved for Q1")
        self.assertEqual(len(self.dept.notes), 2)
        
        # Check that notes contain timestamps
        for note in self.dept.notes:
            self.assertIn("timestamp", note)
            self.assertIn("text", note)

    def test_get_staff_count(self):
        """Test getting staff count."""
        self.assertEqual(self.dept.get_staff_count(), 0)
        
        # Add staff
        self.dept.add_staff("staff1")
        self.dept.add_staff("staff2")
        self.dept.add_staff("staff3")
        self.assertEqual(self.dept.get_staff_count(), 3)

    def test_get_sub_department_count(self):
        """Test getting sub-department count."""
        self.assertEqual(self.dept.get_sub_department_count(), 0)
        
        # Add sub-departments
        sub_dept1 = Department("Ground Operations", "GND")
        sub_dept2 = Department("Air Operations", "AIR")
        self.dept.add_sub_department(sub_dept1)
        self.dept.add_sub_department(sub_dept2)
        self.assertEqual(self.dept.get_sub_department_count(), 2)

    def test_to_dict(self):
        """Test converting department to dictionary."""
        # Add some data to the department
        self.dept.set_manager("manager1")
        self.dept.add_staff("staff1")
        self.dept.add_staff("staff2")
        sub_dept = Department("Ground Operations", "GND")
        self.dept.add_sub_department(sub_dept)
        self.dept.add_note("Initial setup complete")
        
        # Convert to dictionary
        dept_dict = self.dept.to_dict()
        
        # Check dictionary contents
        self.assertEqual(dept_dict["name"], "Operations")
        self.assertEqual(dept_dict["code"], "OPS")
        self.assertEqual(dept_dict["description"], "Airport operations department")
        self.assertEqual(dept_dict["manager_id"], "manager1")
        self.assertEqual(len(dept_dict["staff"]), 2)
        self.assertEqual(len(dept_dict["sub_departments"]), 1)
        self.assertEqual(len(dept_dict["notes"]), 1)

    def test_from_dict(self):
        """Test creating department from dictionary."""
        # Create a department dictionary
        dept_dict = {
            "name": "Security",
            "code": "SEC",
            "description": "Airport security department",
            "manager_id": "manager2",
            "parent_department": "OPS",
            "creation_date": "2023-02-01T00:00:00",
            "staff": ["staff3", "staff4"],
            "sub_departments": ["SCR", "ACC"],
            "location": "Terminal 1, 1st Floor",
            "budget": 800000.0,
            "notes": [
                {"timestamp": "2023-02-01T09:00:00", "text": "Department created"}
            ]
        }
        
        # Create department from dictionary
        dept = Department.from_dict(dept_dict)
        
        # Check department attributes
        self.assertEqual(dept.name, "Security")
        self.assertEqual(dept.code, "SEC")
        self.assertEqual(dept.description, "Airport security department")
        self.assertEqual(dept.manager_id, "manager2")
        self.assertEqual(dept.parent_department, "OPS")
        self.assertEqual(dept.creation_date.strftime("%Y-%m-%d"), "2023-02-01")
        self.assertEqual(len(dept.staff), 2)
        self.assertIn("staff3", dept.staff)
        self.assertIn("staff4", dept.staff)
        self.assertEqual(len(dept.sub_departments), 2)
        self.assertIn("SCR", dept.sub_departments)
        self.assertIn("ACC", dept.sub_departments)
        self.assertEqual(dept.location, "Terminal 1, 1st Floor")
        self.assertEqual(dept.budget, 800000.0)
        self.assertEqual(len(dept.notes), 1)
        self.assertEqual(dept.notes[0]["text"], "Department created")


if __name__ == "__main__":
    unittest.main()