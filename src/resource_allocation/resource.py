from typing import Dict, List, Optional, Any, Set, Tuple, Union
from datetime import datetime, date, time, timedelta
import uuid
from enum import Enum, auto


class ResourceType(Enum):
    """Types of resources available in the airport."""
    GATE = auto()
    CHECK_IN_COUNTER = auto()
    BAGGAGE_CAROUSEL = auto()
    SECURITY_LANE = auto()
    BOARDING_COUNTER = auto()
    INFORMATION_DESK = auto()
    RETAIL_SPACE = auto()
    LOUNGE = auto()
    VEHICLE = auto()
    EQUIPMENT = auto()
    STAFF = auto()
    OTHER = auto()


class ResourceStatus(Enum):
    """Status of a resource."""
    AVAILABLE = auto()
    IN_USE = auto()
    RESERVED = auto()
    MAINTENANCE = auto()
    OUT_OF_SERVICE = auto()
    SCHEDULED = auto()


class Resource:
    """Base class for all airport resources."""
    
    def __init__(self, 
                 name: str, 
                 resource_type: ResourceType,
                 location: str,
                 capacity: int = 1,
                 status: ResourceStatus = ResourceStatus.AVAILABLE,
                 attributes: Dict[str, Any] = None):
        """Initialize a resource.
        
        Args:
            name: Name or identifier of the resource
            resource_type: Type of resource
            location: Location of the resource in the airport
            capacity: Capacity of the resource (default: 1)
            status: Initial status of the resource
            attributes: Additional attributes specific to the resource type
        """
        self.resource_id = str(uuid.uuid4())
        self.name = name
        self.resource_type = resource_type
        self.location = location
        self.capacity = capacity
        self.status = status
        self.attributes = attributes or {}
        
        # Track resource usage
        self.current_usage = 0
        self.utilization_history: List[Dict[str, Any]] = []
        
        # Track status changes
        self.status_history: List[Dict[str, Any]] = [
            {
                "status": status,
                "timestamp": datetime.now(),
                "reason": "Initial status"
            }
        ]
        
        # Track reservations
        self.reservations: List[Dict[str, Any]] = []
        
        # Track maintenance
        self.maintenance_history: List[Dict[str, Any]] = []
        self.next_maintenance: Optional[datetime] = None
        
        # Creation timestamp
        self.created_at = datetime.now()
        self.last_updated = self.created_at
    
    def update_status(self, status: ResourceStatus, reason: str = "") -> None:
        """Update the status of the resource.
        
        Args:
            status: New status to set
            reason: Reason for the status change
        """
        self.status = status
        self.status_history.append({
            "status": status,
            "timestamp": datetime.now(),
            "reason": reason
        })
        self.last_updated = datetime.now()
    
    def reserve(self, 
               reservation_id: str,
               start_time: datetime,
               end_time: datetime,
               requester_id: str,
               usage_amount: int = 1,
               notes: str = "") -> bool:
        """Reserve the resource for a specific time period.
        
        Args:
            reservation_id: Unique identifier for the reservation
            start_time: Start time of the reservation
            end_time: End time of the reservation
            requester_id: ID of the entity requesting the resource
            usage_amount: Amount of capacity to reserve (default: 1)
            notes: Additional notes for the reservation
            
        Returns:
            True if reservation was successful, False otherwise
        """
        # Check if resource has enough capacity
        if not self._has_capacity(start_time, end_time, usage_amount):
            return False
        
        # Create reservation
        reservation = {
            "reservation_id": reservation_id,
            "start_time": start_time,
            "end_time": end_time,
            "requester_id": requester_id,
            "usage_amount": usage_amount,
            "status": "confirmed",
            "created_at": datetime.now(),
            "notes": notes
        }
        
        self.reservations.append(reservation)
        self.last_updated = datetime.now()
        return True
    
    def cancel_reservation(self, reservation_id: str) -> bool:
        """Cancel a reservation.
        
        Args:
            reservation_id: ID of the reservation to cancel
            
        Returns:
            True if cancellation was successful, False if reservation not found
        """
        for i, reservation in enumerate(self.reservations):
            if reservation["reservation_id"] == reservation_id and reservation["status"] == "confirmed":
                self.reservations[i]["status"] = "cancelled"
                self.reservations[i]["cancelled_at"] = datetime.now()
                self.last_updated = datetime.now()
                return True
        return False
    
    def start_usage(self, requester_id: str, usage_amount: int = 1) -> bool:
        """Start using the resource.
        
        Args:
            requester_id: ID of the entity using the resource
            usage_amount: Amount of capacity to use
            
        Returns:
            True if usage was started successfully, False otherwise
        """
        # Check if resource is available and has capacity
        if self.status not in [ResourceStatus.AVAILABLE, ResourceStatus.IN_USE] or \
           self.current_usage + usage_amount > self.capacity:
            return False
        
        # Update usage
        self.current_usage += usage_amount
        usage_record = {
            "requester_id": requester_id,
            "usage_amount": usage_amount,
            "start_time": datetime.now(),
            "end_time": None
        }
        self.utilization_history.append(usage_record)
        
        # Update status if this is the first usage
        if self.status == ResourceStatus.AVAILABLE:
            self.update_status(ResourceStatus.IN_USE, f"Resource in use by {requester_id}")
        
        self.last_updated = datetime.now()
        return True
    
    def end_usage(self, requester_id: str, usage_amount: int = 1) -> bool:
        """End using the resource.
        
        Args:
            requester_id: ID of the entity that was using the resource
            usage_amount: Amount of capacity to release
            
        Returns:
            True if usage was ended successfully, False otherwise
        """
        # Find the usage record
        for i, record in enumerate(self.utilization_history):
            if record["requester_id"] == requester_id and record["end_time"] is None:
                # Update the record
                self.utilization_history[i]["end_time"] = datetime.now()
                
                # Update current usage
                self.current_usage -= min(usage_amount, self.current_usage)
                
                # Update status if no more usage
                if self.current_usage == 0:
                    self.update_status(ResourceStatus.AVAILABLE, "Resource no longer in use")
                
                self.last_updated = datetime.now()
                return True
        
        return False
    
    def schedule_maintenance(self, 
                            start_time: datetime, 
                            end_time: datetime,
                            maintenance_type: str,
                            description: str = "") -> bool:
        """Schedule maintenance for the resource.
        
        Args:
            start_time: Start time of the maintenance
            end_time: End time of the maintenance
            maintenance_type: Type of maintenance
            description: Description of the maintenance
            
        Returns:
            True if maintenance was scheduled successfully, False otherwise
        """
        # Check if there are conflicting reservations
        for reservation in self.reservations:
            if reservation["status"] == "confirmed" and \
               ((start_time <= reservation["start_time"] <= end_time) or \
                (start_time <= reservation["end_time"] <= end_time) or \
                (reservation["start_time"] <= start_time and reservation["end_time"] >= end_time)):
                return False
        
        # Schedule maintenance
        maintenance = {
            "maintenance_id": str(uuid.uuid4()),
            "start_time": start_time,
            "end_time": end_time,
            "maintenance_type": maintenance_type,
            "description": description,
            "status": "scheduled",
            "created_at": datetime.now()
        }
        
        self.maintenance_history.append(maintenance)
        self.next_maintenance = min(start_time, self.next_maintenance) if self.next_maintenance else start_time
        self.last_updated = datetime.now()
        return True
    
    def start_maintenance(self, maintenance_id: str) -> bool:
        """Start a scheduled maintenance.
        
        Args:
            maintenance_id: ID of the maintenance to start
            
        Returns:
            True if maintenance was started successfully, False otherwise
        """
        for i, maintenance in enumerate(self.maintenance_history):
            if maintenance["maintenance_id"] == maintenance_id and maintenance["status"] == "scheduled":
                self.maintenance_history[i]["status"] = "in_progress"
                self.maintenance_history[i]["actual_start_time"] = datetime.now()
                self.update_status(ResourceStatus.MAINTENANCE, "Maintenance in progress")
                self.last_updated = datetime.now()
                return True
        return False
    
    def end_maintenance(self, maintenance_id: str, notes: str = "") -> bool:
        """End a maintenance session.
        
        Args:
            maintenance_id: ID of the maintenance to end
            notes: Notes about the completed maintenance
            
        Returns:
            True if maintenance was ended successfully, False otherwise
        """
        for i, maintenance in enumerate(self.maintenance_history):
            if maintenance["maintenance_id"] == maintenance_id and maintenance["status"] == "in_progress":
                self.maintenance_history[i]["status"] = "completed"
                self.maintenance_history[i]["actual_end_time"] = datetime.now()
                self.maintenance_history[i]["notes"] = notes
                self.update_status(ResourceStatus.AVAILABLE, "Maintenance completed")
                
                # Update next maintenance
                self._update_next_maintenance()
                
                self.last_updated = datetime.now()
                return True
        return False
    
    def get_availability(self, start_time: datetime, end_time: datetime) -> int:
        """Get the available capacity during a specific time period.
        
        Args:
            start_time: Start time of the period
            end_time: End time of the period
            
        Returns:
            Available capacity during the specified period
        """
        # Calculate reserved capacity during the period
        reserved_capacity = 0
        for reservation in self.reservations:
            if reservation["status"] == "confirmed" and \
               ((start_time <= reservation["start_time"] <= end_time) or \
                (start_time <= reservation["end_time"] <= end_time) or \
                (reservation["start_time"] <= start_time and reservation["end_time"] >= end_time)):
                reserved_capacity += reservation["usage_amount"]
        
        # Check for maintenance during the period
        for maintenance in self.maintenance_history:
            if maintenance["status"] in ["scheduled", "in_progress"] and \
               ((start_time <= maintenance["start_time"] <= end_time) or \
                (start_time <= maintenance["end_time"] <= end_time) or \
                (maintenance["start_time"] <= start_time and maintenance["end_time"] >= end_time)):
                return 0  # No availability during maintenance
        
        return max(0, self.capacity - reserved_capacity)
    
    def get_utilization_rate(self, start_time: datetime, end_time: datetime) -> float:
        """Calculate the utilization rate during a specific time period.
        
        Args:
            start_time: Start time of the period
            end_time: End time of the period
            
        Returns:
            Utilization rate as a percentage (0-100)
        """
        total_duration = (end_time - start_time).total_seconds()
        if total_duration <= 0:
            return 0.0
        
        # Calculate usage duration
        usage_duration = 0.0
        for record in self.utilization_history:
            record_start = max(record["start_time"], start_time)
            record_end = record["end_time"] if record["end_time"] else datetime.now()
            record_end = min(record_end, end_time)
            
            if record_start < record_end:
                duration = (record_end - record_start).total_seconds()
                usage_duration += duration * (record["usage_amount"] / self.capacity)
        
        return min(100.0, (usage_duration / total_duration) * 100)
    
    def add_attribute(self, key: str, value: Any) -> None:
        """Add or update an attribute.
        
        Args:
            key: Attribute key
            value: Attribute value
        """
        self.attributes[key] = value
        self.last_updated = datetime.now()
    
    def _has_capacity(self, start_time: datetime, end_time: datetime, usage_amount: int) -> bool:
        """Check if the resource has enough capacity during the specified period.
        
        Args:
            start_time: Start time of the period
            end_time: End time of the period
            usage_amount: Amount of capacity needed
            
        Returns:
            True if there is enough capacity, False otherwise
        """
        # Check for maintenance during the period
        for maintenance in self.maintenance_history:
            if maintenance["status"] in ["scheduled", "in_progress"] and \
               ((start_time <= maintenance["start_time"] <= end_time) or \
                (start_time <= maintenance["end_time"] <= end_time) or \
                (maintenance["start_time"] <= start_time and maintenance["end_time"] >= end_time)):
                return False  # No capacity during maintenance
        
        # Calculate reserved capacity during the period
        reserved_capacity = 0
        for reservation in self.reservations:
            if reservation["status"] == "confirmed" and \
               ((start_time <= reservation["start_time"] <= end_time) or \
                (start_time <= reservation["end_time"] <= end_time) or \
                (reservation["start_time"] <= start_time and reservation["end_time"] >= end_time)):
                reserved_capacity += reservation["usage_amount"]
        
        return reserved_capacity + usage_amount <= self.capacity
    
    def _update_next_maintenance(self) -> None:
        """Update the next scheduled maintenance time."""
        next_time = None
        for maintenance in self.maintenance_history:
            if maintenance["status"] == "scheduled" and \
               (next_time is None or maintenance["start_time"] < next_time):
                next_time = maintenance["start_time"]
        
        self.next_maintenance = next_time
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the resource to a dictionary representation.
        
        Returns:
            Dictionary representation of the resource
        """
        return {
            "resource_id": self.resource_id,
            "name": self.name,
            "resource_type": self.resource_type.name,
            "location": self.location,
            "capacity": self.capacity,
            "status": self.status.name,
            "current_usage": self.current_usage,
            "attributes": self.attributes,
            "next_maintenance": self.next_maintenance.isoformat() if self.next_maintenance else None,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Resource':
        """Create a resource from a dictionary representation.
        
        Args:
            data: Dictionary representation of the resource
            
        Returns:
            Resource object
        """
        resource_type = ResourceType[data["resource_type"]]
        status = ResourceStatus[data["status"]]
        
        resource = cls(
            name=data["name"],
            resource_type=resource_type,
            location=data["location"],
            capacity=data["capacity"],
            status=status,
            attributes=data["attributes"]
        )
        
        resource.resource_id = data["resource_id"]
        resource.current_usage = data["current_usage"]
        resource.created_at = datetime.fromisoformat(data["created_at"])
        resource.last_updated = datetime.fromisoformat(data["last_updated"])
        
        if data["next_maintenance"]:
            resource.next_maintenance = datetime.fromisoformat(data["next_maintenance"])
        
        return resource