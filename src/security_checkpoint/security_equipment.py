from enum import Enum
from typing import Dict, List, Optional, Any
from datetime import datetime, date, timedelta
import uuid


class EquipmentType(Enum):
    """Types of security equipment."""
    X_RAY = "x_ray"  # X-ray scanner for baggage
    BODY_SCANNER = "body_scanner"  # Full body scanner
    METAL_DETECTOR = "metal_detector"  # Walk-through metal detector
    EXPLOSIVE_DETECTOR = "explosive_detector"  # Explosive trace detector
    HANDHELD_METAL_DETECTOR = "handheld_metal_detector"  # Handheld metal detector
    DOCUMENT_SCANNER = "document_scanner"  # Document verification scanner
    CCTV = "cctv"  # Closed-circuit television camera
    BIOMETRIC_SCANNER = "biometric_scanner"  # Biometric identification scanner
    LIQUID_ANALYZER = "liquid_analyzer"  # Liquid analysis equipment
    K9_UNIT = "k9_unit"  # Canine unit for detection


class EquipmentStatus(Enum):
    """Status of security equipment."""
    OPERATIONAL = "operational"  # Equipment is operational
    MAINTENANCE = "maintenance"  # Equipment is under maintenance
    CALIBRATION = "calibration"  # Equipment is being calibrated
    OUT_OF_SERVICE = "out_of_service"  # Equipment is out of service
    STANDBY = "standby"  # Equipment is on standby
    TESTING = "testing"  # Equipment is being tested


class SecurityEquipment:
    """Represents security equipment used at airport checkpoints."""
    
    def __init__(self,
                 equipment_id: Optional[str] = None,
                 equipment_type: EquipmentType = EquipmentType.X_RAY,
                 model: str = "",
                 serial_number: str = "",
                 manufacturer: str = "",
                 status: EquipmentStatus = EquipmentStatus.STANDBY):
        """Initialize security equipment.
        
        Args:
            equipment_id: Unique identifier for the equipment (auto-generated if None)
            equipment_type: Type of security equipment
            model: Equipment model name/number
            serial_number: Equipment serial number
            manufacturer: Equipment manufacturer
            status: Current operational status of the equipment
        """
        self.equipment_id = equipment_id or str(uuid.uuid4())
        self.equipment_type = equipment_type
        self.model = model
        self.serial_number = serial_number
        self.manufacturer = manufacturer
        self.status = status
        
        # Location and assignment
        self.checkpoint_id: Optional[str] = None  # Checkpoint ID
        self.lane_id: Optional[str] = None  # Lane ID
        
        # Operational data
        self.installation_date: Optional[date] = None
        self.last_maintenance_date: Optional[date] = None
        self.next_maintenance_date: Optional[date] = None
        self.last_calibration_date: Optional[date] = None
        self.next_calibration_date: Optional[date] = None
        self.operational_hours: int = 0
        self.items_processed: int = 0
        self.alerts_triggered: int = 0
        
        # Maintenance history
        self.maintenance_history: List[Dict[str, Any]] = []
        self.calibration_history: List[Dict[str, Any]] = []
        self.incident_history: List[Dict[str, Any]] = []
        
        # Technical specifications
        self.specifications: Dict[str, Any] = {}
        
        # System tracking
        self.last_updated = datetime.now()
        self.notes: List[Dict[str, Any]] = []
    
    def update_status(self, new_status: EquipmentStatus, reason: str = "") -> None:
        """Update the equipment's status.
        
        Args:
            new_status: The new status to set
            reason: Reason for the status change
        """
        old_status = self.status
        self.status = new_status
        self.last_updated = datetime.now()
        
        # Add a note about the status change
        self.add_note(f"Status changed from {old_status.value} to {new_status.value}: {reason}")
    
    def assign_to_checkpoint(self, checkpoint_id: str) -> None:
        """Assign the equipment to a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to assign to
        """
        self.checkpoint_id = checkpoint_id
        self.last_updated = datetime.now()
        self.add_note(f"Assigned to checkpoint {checkpoint_id}")
    
    def assign_to_lane(self, lane_id: str) -> None:
        """Assign the equipment to a security lane.
        
        Args:
            lane_id: ID of the lane to assign to
        """
        self.lane_id = lane_id
        self.last_updated = datetime.now()
        self.add_note(f"Assigned to lane {lane_id}")
    
    def unassign(self) -> None:
        """Unassign the equipment from current checkpoint and lane."""
        prev_checkpoint = self.checkpoint_id
        prev_lane = self.lane_id
        
        self.checkpoint_id = None
        self.lane_id = None
        self.last_updated = datetime.now()
        
        self.add_note(f"Unassigned from checkpoint {prev_checkpoint} and lane {prev_lane}")
    
    def set_installation_date(self, installation_date: date) -> None:
        """Set the equipment installation date.
        
        Args:
            installation_date: Date the equipment was installed
        """
        self.installation_date = installation_date
        self.last_updated = datetime.now()
    
    def record_maintenance(self, technician: str, description: str, 
                           parts_replaced: List[str] = None) -> None:
        """Record maintenance performed on the equipment.
        
        Args:
            technician: Name of the technician who performed the maintenance
            description: Description of the maintenance performed
            parts_replaced: List of parts that were replaced
        """
        if parts_replaced is None:
            parts_replaced = []
        
        maintenance_record = {
            "date": datetime.now().isoformat(),
            "technician": technician,
            "description": description,
            "parts_replaced": parts_replaced
        }
        
        self.maintenance_history.append(maintenance_record)
        self.last_maintenance_date = datetime.now().date()
        
        # Set next maintenance date (default to 3 months from now)
        self.next_maintenance_date = datetime.now().date() + timedelta(days=90)
        
        self.last_updated = datetime.now()
        self.add_note(f"Maintenance performed by {technician}")
    
    def schedule_maintenance(self, scheduled_date: date, reason: str = "Regular maintenance") -> None:
        """Schedule maintenance for the equipment.
        
        Args:
            scheduled_date: Date when maintenance is scheduled
            reason: Reason for the maintenance
        """
        self.next_maintenance_date = scheduled_date
        self.last_updated = datetime.now()
        self.add_note(f"Maintenance scheduled for {scheduled_date.isoformat()}: {reason}")
    
    def record_calibration(self, technician: str, description: str, 
                           results: Dict[str, Any] = None) -> None:
        """Record calibration performed on the equipment.
        
        Args:
            technician: Name of the technician who performed the calibration
            description: Description of the calibration performed
            results: Calibration test results
        """
        if results is None:
            results = {}
        
        calibration_record = {
            "date": datetime.now().isoformat(),
            "technician": technician,
            "description": description,
            "results": results
        }
        
        self.calibration_history.append(calibration_record)
        self.last_calibration_date = datetime.now().date()
        
        # Set next calibration date (default to 1 month from now)
        self.next_calibration_date = datetime.now().date() + timedelta(days=30)
        
        self.last_updated = datetime.now()
        self.add_note(f"Calibration performed by {technician}")
    
    def schedule_calibration(self, scheduled_date: date) -> None:
        """Schedule calibration for the equipment.
        
        Args:
            scheduled_date: Date when calibration is scheduled
        """
        self.next_calibration_date = scheduled_date
        self.last_updated = datetime.now()
        self.add_note(f"Calibration scheduled for {scheduled_date.isoformat()}")
    
    def record_incident(self, incident_type: str, description: str, 
                        severity: str = "low") -> None:
        """Record an incident involving the equipment.
        
        Args:
            incident_type: Type of incident
            description: Description of what happened
            severity: Severity level (low, medium, high)
        """
        incident_record = {
            "date": datetime.now().isoformat(),
            "type": incident_type,
            "description": description,
            "severity": severity
        }
        
        self.incident_history.append(incident_record)
        self.last_updated = datetime.now()
        self.add_note(f"Incident recorded: {incident_type} - {severity} severity")
        
        # If it's a high severity incident, mark equipment as out of service
        if severity.lower() == "high":
            self.update_status(EquipmentStatus.OUT_OF_SERVICE, f"High severity incident: {incident_type}")
    
    def record_item_processed(self) -> None:
        """Record that an item has been processed by this equipment."""
        self.items_processed += 1
        self.operational_hours += 1/60  # Assuming 1 minute per item as a rough estimate
        self.last_updated = datetime.now()
    
    def record_alert_triggered(self) -> None:
        """Record that an alert was triggered by this equipment."""
        self.alerts_triggered += 1
        self.last_updated = datetime.now()
    
    def add_specification(self, spec_name: str, spec_value: Any) -> None:
        """Add a technical specification for the equipment.
        
        Args:
            spec_name: Name of the specification
            spec_value: Value of the specification
        """
        self.specifications[spec_name] = spec_value
        self.last_updated = datetime.now()
    
    def add_note(self, note: str) -> None:
        """Add a note about the equipment.
        
        Args:
            note: The note text to add
        """
        self.notes.append({
            "timestamp": datetime.now().isoformat(),
            "note": note
        })
    
    def needs_maintenance(self) -> bool:
        """Check if the equipment needs maintenance.
        
        Returns:
            True if maintenance is needed, False otherwise
        """
        if not self.next_maintenance_date:
            return False
        
        return datetime.now().date() >= self.next_maintenance_date
    
    def needs_calibration(self) -> bool:
        """Check if the equipment needs calibration.
        
        Returns:
            True if calibration is needed, False otherwise
        """
        if not self.next_calibration_date:
            return False
        
        return datetime.now().date() >= self.next_calibration_date
    
    def get_age(self) -> Optional[int]:
        """Get the age of the equipment in days.
        
        Returns:
            Age in days, or None if installation date not set
        """
        if not self.installation_date:
            return None
        
        delta = datetime.now().date() - self.installation_date
        return delta.days
    
    def get_alert_rate(self) -> float:
        """Calculate the alert rate (alerts per 100 items processed).
        
        Returns:
            Alert rate as a percentage
        """
        if self.items_processed == 0:
            return 0.0
        
        return (self.alerts_triggered / self.items_processed) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the security equipment to a dictionary representation.
        
        Returns:
            Dictionary representation of the security equipment
        """
        return {
            "equipment_id": self.equipment_id,
            "equipment_type": self.equipment_type.value,
            "model": self.model,
            "serial_number": self.serial_number,
            "manufacturer": self.manufacturer,
            "status": self.status.value,
            "checkpoint_id": self.checkpoint_id,
            "lane_id": self.lane_id,
            "installation_date": self.installation_date.isoformat() if self.installation_date else None,
            "last_maintenance_date": self.last_maintenance_date.isoformat() if self.last_maintenance_date else None,
            "next_maintenance_date": self.next_maintenance_date.isoformat() if self.next_maintenance_date else None,
            "last_calibration_date": self.last_calibration_date.isoformat() if self.last_calibration_date else None,
            "next_calibration_date": self.next_calibration_date.isoformat() if self.next_calibration_date else None,
            "operational_hours": self.operational_hours,
            "items_processed": self.items_processed,
            "alerts_triggered": self.alerts_triggered,
            "maintenance_history": self.maintenance_history,
            "calibration_history": self.calibration_history,
            "incident_history": self.incident_history,
            "specifications": self.specifications,
            "last_updated": self.last_updated.isoformat(),
            "notes": self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SecurityEquipment':
        """Create security equipment from a dictionary representation.
        
        Args:
            data: Dictionary representation of security equipment
            
        Returns:
            SecurityEquipment object
        """
        equipment = cls(
            equipment_id=data.get("equipment_id"),
            equipment_type=EquipmentType(data.get("equipment_type", EquipmentType.X_RAY.value)),
            model=data.get("model", ""),
            serial_number=data.get("serial_number", ""),
            manufacturer=data.get("manufacturer", ""),
            status=EquipmentStatus(data.get("status", EquipmentStatus.STANDBY.value))
        )
        
        # Set location and assignment
        equipment.checkpoint_id = data.get("checkpoint_id")
        equipment.lane_id = data.get("lane_id")
        
        # Set operational data
        if "installation_date" in data and data["installation_date"]:
            try:
                equipment.installation_date = date.fromisoformat(data["installation_date"])
            except (ValueError, TypeError):
                equipment.installation_date = None
        
        if "last_maintenance_date" in data and data["last_maintenance_date"]:
            try:
                equipment.last_maintenance_date = date.fromisoformat(data["last_maintenance_date"])
            except (ValueError, TypeError):
                equipment.last_maintenance_date = None
        
        if "next_maintenance_date" in data and data["next_maintenance_date"]:
            try:
                equipment.next_maintenance_date = date.fromisoformat(data["next_maintenance_date"])
            except (ValueError, TypeError):
                equipment.next_maintenance_date = None
        
        if "last_calibration_date" in data and data["last_calibration_date"]:
            try:
                equipment.last_calibration_date = date.fromisoformat(data["last_calibration_date"])
            except (ValueError, TypeError):
                equipment.last_calibration_date = None
        
        if "next_calibration_date" in data and data["next_calibration_date"]:
            try:
                equipment.next_calibration_date = date.fromisoformat(data["next_calibration_date"])
            except (ValueError, TypeError):
                equipment.next_calibration_date = None
        
        equipment.operational_hours = data.get("operational_hours", 0)
        equipment.items_processed = data.get("items_processed", 0)
        equipment.alerts_triggered = data.get("alerts_triggered", 0)
        
        # Set maintenance history
        equipment.maintenance_history = data.get("maintenance_history", [])
        equipment.calibration_history = data.get("calibration_history", [])
        equipment.incident_history = data.get("incident_history", [])
        
        # Set technical specifications
        equipment.specifications = data.get("specifications", {})
        
        # Set system tracking
        if "last_updated" in data:
            try:
                equipment.last_updated = datetime.fromisoformat(data["last_updated"])
            except (ValueError, TypeError):
                equipment.last_updated = datetime.now()
        
        equipment.notes = data.get("notes", [])
        
        return equipment
    
    def __str__(self) -> str:
        """String representation of the security equipment.
        
        Returns:
            String representation
        """
        return f"{self.equipment_type.value} - {self.model} ({self.serial_number}): {self.status.value}"