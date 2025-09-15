from typing import Dict, List, Optional, Any, Set, Tuple, Union
from datetime import datetime
import uuid

from .resource import Resource, ResourceType, ResourceStatus


class ResourceGroup:
    """A group of related resources that can be managed together."""
    
    def __init__(self, 
                 name: str,
                 description: str = "",
                 group_type: str = "general"):
        """Initialize a resource group.
        
        Args:
            name: Name of the group
            description: Description of the group
            group_type: Type of group (e.g., "terminal", "gate_area", "security_zone")
        """
        self.id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.group_type = group_type
        self.resources = {}  # Map of resource ID to resource
        self.attributes = {}  # Additional attributes
        self.created_at = datetime.now()
        self.last_updated = self.created_at
    
    def add_resource(self, resource: Resource) -> None:
        """Add a resource to the group.
        
        Args:
            resource: Resource to add
        """
        if resource.id not in self.resources:
            self.resources[resource.id] = resource
            self.last_updated = datetime.now()
    
    def remove_resource(self, resource_id: str) -> bool:
        """Remove a resource from the group.
        
        Args:
            resource_id: ID of the resource to remove
            
        Returns:
            True if removed, False if not found
        """
        if resource_id in self.resources:
            del self.resources[resource_id]
            self.last_updated = datetime.now()
            return True
        return False
    
    def get_resource(self, resource_id: str) -> Optional[Resource]:
        """Get a resource by ID.
        
        Args:
            resource_id: ID of the resource
            
        Returns:
            Resource if found, None otherwise
        """
        return self.resources.get(resource_id)
    
    def get_resources_by_type(self, resource_type: ResourceType) -> List[Resource]:
        """Get all resources of a specific type.
        
        Args:
            resource_type: Type of resources to get
            
        Returns:
            List of resources of the specified type
        """
        return [r for r in self.resources.values() if r.resource_type == resource_type]
    
    def get_resources_by_status(self, status: ResourceStatus) -> List[Resource]:
        """Get all resources with a specific status.
        
        Args:
            status: Status of resources to get
            
        Returns:
            List of resources with the specified status
        """
        return [r for r in self.resources.values() if r.status == status]
    
    def get_resources_by_location(self, location: str) -> List[Resource]:
        """Get all resources at a specific location.
        
        Args:
            location: Location of resources to get
            
        Returns:
            List of resources at the specified location
        """
        return [r for r in self.resources.values() if r.location == location]
    
    def get_available_resources(self) -> List[Resource]:
        """Get all available resources in the group.
        
        Returns:
            List of available resources
        """
        return self.get_resources_by_status(ResourceStatus.AVAILABLE)
    
    def get_resource_count(self) -> int:
        """Get the total number of resources in the group.
        
        Returns:
            Number of resources
        """
        return len(self.resources)
    
    def get_resource_count_by_type(self) -> Dict[ResourceType, int]:
        """Get the count of resources by type.
        
        Returns:
            Dictionary mapping resource types to counts
        """
        counts = {}
        for resource in self.resources.values():
            if resource.resource_type not in counts:
                counts[resource.resource_type] = 0
            counts[resource.resource_type] += 1
        return counts
    
    def get_resource_count_by_status(self) -> Dict[ResourceStatus, int]:
        """Get the count of resources by status.
        
        Returns:
            Dictionary mapping resource statuses to counts
        """
        counts = {}
        for resource in self.resources.values():
            if resource.status not in counts:
                counts[resource.status] = 0
            counts[resource.status] += 1
        return counts
    
    def update_all_resources_status(self, status: ResourceStatus) -> int:
        """Update the status of all resources in the group.
        
        Args:
            status: New status
            
        Returns:
            Number of resources updated
        """
        count = 0
        for resource in self.resources.values():
            resource.update_status(status)
            count += 1
        
        if count > 0:
            self.last_updated = datetime.now()
        
        return count
    
    def add_attribute(self, key: str, value: Any) -> None:
        """Add or update an attribute.
        
        Args:
            key: Attribute key
            value: Attribute value
        """
        self.attributes[key] = value
        self.last_updated = datetime.now()
    
    def get_attribute(self, key: str, default: Any = None) -> Any:
        """Get an attribute value.
        
        Args:
            key: Attribute key
            default: Default value if not found
            
        Returns:
            Attribute value or default
        """
        return self.attributes.get(key, default)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the group to a dictionary.
        
        Returns:
            Dictionary representation of the group
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "group_type": self.group_type,
            "resource_ids": list(self.resources.keys()),
            "attributes": self.attributes,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any], resources: Dict[str, Resource] = None) -> 'ResourceGroup':
        """Create a ResourceGroup from a dictionary.
        
        Args:
            data: Dictionary representation of the group
            resources: Dictionary mapping resource IDs to Resource objects
            
        Returns:
            ResourceGroup object
        """
        group = cls(
            name=data["name"],
            description=data["description"],
            group_type=data["group_type"]
        )
        
        group.id = data["id"]
        group.attributes = data["attributes"]
        group.created_at = datetime.fromisoformat(data["created_at"])
        group.last_updated = datetime.fromisoformat(data["last_updated"])
        
        # Add resources if provided
        if resources:
            for resource_id in data["resource_ids"]:
                if resource_id in resources:
                    group.add_resource(resources[resource_id])
        
        return group


class TerminalResourceGroup(ResourceGroup):
    """Resource group specifically for terminal resources."""
    
    def __init__(self, 
                 terminal_id: str,
                 terminal_name: str,
                 description: str = ""):
        """Initialize a terminal resource group.
        
        Args:
            terminal_id: ID of the terminal
            terminal_name: Name of the terminal
            description: Description of the terminal
        """
        super().__init__(
            name=f"Terminal {terminal_name}",
            description=description,
            group_type="terminal"
        )
        
        self.add_attribute("terminal_id", terminal_id)
        self.add_attribute("terminal_name", terminal_name)
    
    @property
    def terminal_id(self) -> str:
        """Get the terminal ID."""
        return self.get_attribute("terminal_id")
    
    @property
    def terminal_name(self) -> str:
        """Get the terminal name."""
        return self.get_attribute("terminal_name")
    
    def get_gates(self) -> List[Resource]:
        """Get all gates in the terminal.
        
        Returns:
            List of gate resources
        """
        return self.get_resources_by_type(ResourceType.GATE)
    
    def get_check_in_counters(self) -> List[Resource]:
        """Get all check-in counters in the terminal.
        
        Returns:
            List of check-in counter resources
        """
        return self.get_resources_by_type(ResourceType.CHECK_IN_COUNTER)
    
    def get_baggage_carousels(self) -> List[Resource]:
        """Get all baggage carousels in the terminal.
        
        Returns:
            List of baggage carousel resources
        """
        return self.get_resources_by_type(ResourceType.BAGGAGE_CAROUSEL)
    
    def get_security_lanes(self) -> List[Resource]:
        """Get all security lanes in the terminal.
        
        Returns:
            List of security lane resources
        """
        return self.get_resources_by_type(ResourceType.SECURITY_LANE)


class SecurityCheckpointResourceGroup(ResourceGroup):
    """Resource group specifically for security checkpoint resources."""
    
    def __init__(self, 
                 checkpoint_id: str,
                 checkpoint_name: str,
                 terminal_id: str,
                 location: str,
                 description: str = ""):
        """Initialize a security checkpoint resource group.
        
        Args:
            checkpoint_id: ID of the checkpoint
            checkpoint_name: Name of the checkpoint
            terminal_id: ID of the terminal
            location: Location of the checkpoint
            description: Description of the checkpoint
        """
        super().__init__(
            name=f"Security Checkpoint {checkpoint_name}",
            description=description,
            group_type="security_checkpoint"
        )
        
        self.add_attribute("checkpoint_id", checkpoint_id)
        self.add_attribute("checkpoint_name", checkpoint_name)
        self.add_attribute("terminal_id", terminal_id)
        self.add_attribute("location", location)
    
    @property
    def checkpoint_id(self) -> str:
        """Get the checkpoint ID."""
        return self.get_attribute("checkpoint_id")
    
    @property
    def checkpoint_name(self) -> str:
        """Get the checkpoint name."""
        return self.get_attribute("checkpoint_name")
    
    @property
    def terminal_id(self) -> str:
        """Get the terminal ID."""
        return self.get_attribute("terminal_id")
    
    @property
    def location(self) -> str:
        """Get the checkpoint location."""
        return self.get_attribute("location")
    
    def get_security_lanes(self) -> List[Resource]:
        """Get all security lanes in the checkpoint.
        
        Returns:
            List of security lane resources
        """
        return self.get_resources_by_type(ResourceType.SECURITY_LANE)
    
    def get_security_equipment(self) -> List[Resource]:
        """Get all security equipment in the checkpoint.
        
        Returns:
            List of security equipment resources
        """
        return self.get_resources_by_type(ResourceType.SECURITY_EQUIPMENT)
    
    def get_open_lanes(self) -> List[Resource]:
        """Get all open security lanes in the checkpoint.
        
        Returns:
            List of open security lane resources
        """
        return [r for r in self.get_security_lanes() if r.status == ResourceStatus.AVAILABLE]
    
    def get_closed_lanes(self) -> List[Resource]:
        """Get all closed security lanes in the checkpoint.
        
        Returns:
            List of closed security lane resources
        """
        return [r for r in self.get_security_lanes() if r.status == ResourceStatus.UNAVAILABLE]
    
    def get_total_capacity(self) -> int:
        """Get the total passenger capacity of all lanes.
        
        Returns:
            Total capacity in passengers per hour
        """
        return sum(r.attributes.get("processing_rate", 0) for r in self.get_security_lanes())
    
    def get_current_capacity(self) -> int:
        """Get the current passenger capacity of open lanes.
        
        Returns:
            Current capacity in passengers per hour
        """
        return sum(r.attributes.get("processing_rate", 0) for r in self.get_open_lanes())
    
    def get_total_queue_length(self) -> int:
        """Get the total queue length across all lanes.
        
        Returns:
            Total queue length
        """
        return sum(r.attributes.get("current_queue_length", 0) for r in self.get_security_lanes())
    
    def estimate_average_wait_time(self) -> float:
        """Estimate the average wait time across all open lanes.
        
        Returns:
            Average wait time in minutes
        """
        open_lanes = self.get_open_lanes()
        if not open_lanes:
            return 0.0
        
        total_wait_time = 0.0
        for lane in open_lanes:
            if "processing_rate" in lane.attributes and lane.attributes["processing_rate"] > 0:
                queue_length = lane.attributes.get("current_queue_length", 0)
                processing_rate = lane.attributes["processing_rate"]
                wait_time = (queue_length / processing_rate) * 60.0
                total_wait_time += wait_time
        
        return total_wait_time / len(open_lanes) if open_lanes else 0.0