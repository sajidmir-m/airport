from typing import Dict, List, Optional
import uuid
from datetime import datetime


class Department:
    """Class representing an airport department."""

    def __init__(self, name: str, code: str = None, description: str = None, 
                 manager_id: str = None, parent_department_id: str = None):
        """
        Initialize a new department.
        
        Args:
            name: Name of the department
            code: Department code
            description: Description of the department
            manager_id: ID of the department manager
            parent_department_id: ID of the parent department
        """
        self.department_id = str(uuid.uuid4())
        self.name = name
        self.code = code if code else name[:3].upper()
        self.description = description
        self.manager_id = manager_id
        self.parent_department_id = parent_department_id
        self.created_date = datetime.now()
        self.staff_ids = []
        self.sub_department_ids = []
        self.location = None
        self.budget = {}
        self.notes = []

    def add_staff(self, staff_id: str) -> None:
        """
        Add a staff member to the department.
        
        Args:
            staff_id: ID of the staff member
        """
        if staff_id not in self.staff_ids:
            self.staff_ids.append(staff_id)

    def remove_staff(self, staff_id: str) -> bool:
        """
        Remove a staff member from the department.
        
        Args:
            staff_id: ID of the staff member
            
        Returns:
            True if the staff member was removed, False otherwise
        """
        if staff_id in self.staff_ids:
            self.staff_ids.remove(staff_id)
            return True
        return False

    def set_manager(self, manager_id: str) -> None:
        """
        Set the department manager.
        
        Args:
            manager_id: ID of the manager
        """
        old_manager = self.manager_id
        self.manager_id = manager_id
        
        # Add a note about the manager change
        self.add_note(f"Manager changed from {old_manager} to {manager_id}")
        
        # Ensure the manager is in the staff list
        if manager_id and manager_id not in self.staff_ids:
            self.add_staff(manager_id)

    def add_sub_department(self, department_id: str) -> None:
        """
        Add a sub-department to the department.
        
        Args:
            department_id: ID of the sub-department
        """
        if department_id not in self.sub_department_ids:
            self.sub_department_ids.append(department_id)

    def remove_sub_department(self, department_id: str) -> bool:
        """
        Remove a sub-department from the department.
        
        Args:
            department_id: ID of the sub-department
            
        Returns:
            True if the sub-department was removed, False otherwise
        """
        if department_id in self.sub_department_ids:
            self.sub_department_ids.remove(department_id)
            return True
        return False

    def set_location(self, building: str = None, floor: str = None, 
                    room: str = None, area: str = None) -> None:
        """
        Set the department location.
        
        Args:
            building: Building where the department is located
            floor: Floor where the department is located
            room: Room where the department is located
            area: Area where the department is located
        """
        self.location = {
            "building": building,
            "floor": floor,
            "room": room,
            "area": area,
            "updated_date": datetime.now()
        }

    def set_budget(self, fiscal_year: str, amount: float, currency: str = "USD") -> None:
        """
        Set the department budget.
        
        Args:
            fiscal_year: Fiscal year for the budget
            amount: Budget amount
            currency: Currency of the budget
        """
        old_budget = self.budget.get(fiscal_year)
        
        self.budget[fiscal_year] = {
            "amount": amount,
            "currency": currency,
            "updated_date": datetime.now()
        }
        
        if not hasattr(self, "budget_history"):
            self.budget_history = {}
        
        if fiscal_year not in self.budget_history:
            self.budget_history[fiscal_year] = []
        
        if old_budget:
            self.budget_history[fiscal_year].append(old_budget)

    def add_note(self, note: str, author: str = "System") -> None:
        """
        Add a note about the department.
        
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

    def get_staff_count(self) -> int:
        """
        Get the number of staff members in the department.
        
        Returns:
            Number of staff members
        """
        return len(self.staff_ids)

    def get_sub_department_count(self) -> int:
        """
        Get the number of sub-departments in the department.
        
        Returns:
            Number of sub-departments
        """
        return len(self.sub_department_ids)

    def to_dict(self) -> Dict:
        """
        Convert the department object to a dictionary.
        
        Returns:
            Dictionary representation of the department
        """
        return {
            "department_id": self.department_id,
            "name": self.name,
            "code": self.code,
            "description": self.description,
            "manager_id": self.manager_id,
            "parent_department_id": self.parent_department_id,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "staff_ids": self.staff_ids,
            "sub_department_ids": self.sub_department_ids,
            "location": {
                **self.location,
                "updated_date": self.location["updated_date"].isoformat() if self.location and self.location.get("updated_date") else None
            } if self.location else None,
            "budget": {
                fiscal_year: {
                    **budget,
                    "updated_date": budget["updated_date"].isoformat() if budget.get("updated_date") else None
                } for fiscal_year, budget in self.budget.items()
            },
            "notes": [{
                **note,
                "timestamp": note["timestamp"].isoformat() if note.get("timestamp") else None
            } for note in self.notes]
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Department':
        """
        Create a department object from a dictionary.
        
        Args:
            data: Dictionary representation of a department
            
        Returns:
            Department object
        """
        department = cls(
            name=data["name"],
            code=data.get("code"),
            description=data.get("description"),
            manager_id=data.get("manager_id"),
            parent_department_id=data.get("parent_department_id")
        )
        
        department.department_id = data["department_id"]
        department.created_date = datetime.fromisoformat(data["created_date"]) if data.get("created_date") else None
        department.staff_ids = data.get("staff_ids", [])
        department.sub_department_ids = data.get("sub_department_ids", [])
        department.location = data.get("location")
        department.budget = data.get("budget", {})
        department.notes = data.get("notes", [])
        
        return department