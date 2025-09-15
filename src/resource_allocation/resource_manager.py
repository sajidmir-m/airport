from typing import Dict, List, Optional, Any, Set, Tuple, Union
from datetime import datetime, date, time, timedelta
import json
import os
import uuid

from .resource import Resource, ResourceType, ResourceStatus


class ResourceAllocationManager:
    """Manager class for airport resource allocation."""
    
    def __init__(self, data_dir: str = ""):
        """Initialize the resource allocation manager.
        
        Args:
            data_dir: Directory for storing resource allocation data
        """
        self.data_dir = data_dir
        
        # Create data directory if it doesn't exist
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # Data stores
        self.resources: Dict[str, Resource] = {}
        self.resource_groups: Dict[str, List[str]] = {}
        self.reservations: Dict[str, Dict[str, Any]] = {}
        
        # System statistics
        self.system_stats = {
            "total_resources": 0,
            "available_resources": 0,
            "in_use_resources": 0,
            "maintenance_resources": 0,
            "out_of_service_resources": 0,
            "total_capacity": 0,
            "used_capacity": 0,
            "average_utilization_rate": 0.0,
            "total_reservations_today": 0,
            "active_reservations": 0
        }
        
        # Daily statistics history
        self.daily_stats: Dict[str, Dict[str, Any]] = {}
        
        # Last system update
        self.last_updated = datetime.now()
    
    # Resource Management
    
    def register_resource(self, resource: Resource) -> str:
        """Register a new resource in the system.
        
        Args:
            resource: Resource object to register
            
        Returns:
            ID of the registered resource
        """
        self.resources[resource.resource_id] = resource
        self._update_system_stats()
        self.last_updated = datetime.now()
        return resource.resource_id
    
    def create_resource(self, 
                       name: str, 
                       resource_type: ResourceType,
                       location: str,
                       capacity: int = 1,
                       status: ResourceStatus = ResourceStatus.AVAILABLE,
                       attributes: Dict[str, Any] = None) -> Resource:
        """Create and register a new resource.
        
        Args:
            name: Name or identifier of the resource
            resource_type: Type of resource
            location: Location of the resource in the airport
            capacity: Capacity of the resource
            status: Initial status of the resource
            attributes: Additional attributes specific to the resource type
            
        Returns:
            Newly created Resource object
        """
        resource = Resource(
            name=name,
            resource_type=resource_type,
            location=location,
            capacity=capacity,
            status=status,
            attributes=attributes
        )
        
        self.register_resource(resource)
        return resource
    
    def get_resource(self, resource_id: str) -> Optional[Resource]:
        """Get a resource by ID.
        
        Args:
            resource_id: ID of the resource to retrieve
            
        Returns:
            Resource object if found, None otherwise
        """
        return self.resources.get(resource_id)
    
    def get_resources_by_type(self, resource_type: ResourceType) -> List[Resource]:
        """Get all resources of a specific type.
        
        Args:
            resource_type: Type to filter by
            
        Returns:
            List of Resource objects of the specified type
        """
        return [r for r in self.resources.values() if r.resource_type == resource_type]
    
    def get_resources_by_status(self, status: ResourceStatus) -> List[Resource]:
        """Get all resources with a specific status.
        
        Args:
            status: Status to filter by
            
        Returns:
            List of Resource objects with the specified status
        """
        return [r for r in self.resources.values() if r.status == status]
    
    def get_resources_by_location(self, location: str) -> List[Resource]:
        """Get all resources at a specific location.
        
        Args:
            location: Location to filter by
            
        Returns:
            List of Resource objects at the specified location
        """
        return [r for r in self.resources.values() if r.location == location]
    
    def update_resource_status(self, resource_id: str, 
                             status: ResourceStatus, reason: str = "") -> bool:
        """Update the status of a resource.
        
        Args:
            resource_id: ID of the resource to update
            status: New status to set
            reason: Reason for the status change
            
        Returns:
            True if successful, False if resource not found
        """
        resource = self.get_resource(resource_id)
        if not resource:
            return False
        
        resource.update_status(status, reason)
        self._update_system_stats()
        self.last_updated = datetime.now()
        return True
    
    # Resource Groups
    
    def create_resource_group(self, group_name: str, resource_ids: List[str] = None) -> str:
        """Create a new resource group.
        
        Args:
            group_name: Name of the group
            resource_ids: List of resource IDs to add to the group
            
        Returns:
            ID of the created group
        """
        group_id = str(uuid.uuid4())
        self.resource_groups[group_id] = {
            "group_id": group_id,
            "name": group_name,
            "resource_ids": resource_ids or [],
            "created_at": datetime.now(),
            "last_updated": datetime.now()
        }
        self.last_updated = datetime.now()
        return group_id
    
    def add_resource_to_group(self, group_id: str, resource_id: str) -> bool:
        """Add a resource to a group.
        
        Args:
            group_id: ID of the group
            resource_id: ID of the resource to add
            
        Returns:
            True if successful, False if group or resource not found
        """
        if group_id not in self.resource_groups or resource_id not in self.resources:
            return False
        
        if resource_id not in self.resource_groups[group_id]["resource_ids"]:
            self.resource_groups[group_id]["resource_ids"].append(resource_id)
            self.resource_groups[group_id]["last_updated"] = datetime.now()
            self.last_updated = datetime.now()
        
        return True
    
    def remove_resource_from_group(self, group_id: str, resource_id: str) -> bool:
        """Remove a resource from a group.
        
        Args:
            group_id: ID of the group
            resource_id: ID of the resource to remove
            
        Returns:
            True if successful, False if group not found or resource not in group
        """
        if group_id not in self.resource_groups:
            return False
        
        if resource_id in self.resource_groups[group_id]["resource_ids"]:
            self.resource_groups[group_id]["resource_ids"].remove(resource_id)
            self.resource_groups[group_id]["last_updated"] = datetime.now()
            self.last_updated = datetime.now()
            return True
        
        return False
    
    def get_resources_in_group(self, group_id: str) -> List[Resource]:
        """Get all resources in a group.
        
        Args:
            group_id: ID of the group
            
        Returns:
            List of Resource objects in the group
        """
        if group_id not in self.resource_groups:
            return []
        
        resources = []
        for resource_id in self.resource_groups[group_id]["resource_ids"]:
            resource = self.get_resource(resource_id)
            if resource:
                resources.append(resource)
        
        return resources
    
    # Reservation Management
    
    def create_reservation(self, 
                          resource_id: str,
                          requester_id: str,
                          start_time: datetime,
                          end_time: datetime,
                          usage_amount: int = 1,
                          notes: str = "") -> Optional[str]:
        """Create a new reservation for a resource.
        
        Args:
            resource_id: ID of the resource to reserve
            requester_id: ID of the entity requesting the resource
            start_time: Start time of the reservation
            end_time: End time of the reservation
            usage_amount: Amount of capacity to reserve
            notes: Additional notes for the reservation
            
        Returns:
            Reservation ID if successful, None otherwise
        """
        resource = self.get_resource(resource_id)
        if not resource:
            return None
        
        reservation_id = str(uuid.uuid4())
        success = resource.reserve(
            reservation_id=reservation_id,
            start_time=start_time,
            end_time=end_time,
            requester_id=requester_id,
            usage_amount=usage_amount,
            notes=notes
        )
        
        if success:
            self.reservations[reservation_id] = {
                "reservation_id": reservation_id,
                "resource_id": resource_id,
                "requester_id": requester_id,
                "start_time": start_time,
                "end_time": end_time,
                "usage_amount": usage_amount,
                "status": "confirmed",
                "created_at": datetime.now(),
                "notes": notes
            }
            
            # Update system stats
            self._update_reservation_stats()
            self.last_updated = datetime.now()
            return reservation_id
        
        return None
    
    def cancel_reservation(self, reservation_id: str) -> bool:
        """Cancel a reservation.
        
        Args:
            reservation_id: ID of the reservation to cancel
            
        Returns:
            True if cancellation was successful, False if reservation not found
        """
        if reservation_id not in self.reservations:
            return False
        
        resource_id = self.reservations[reservation_id]["resource_id"]
        resource = self.get_resource(resource_id)
        if not resource:
            return False
        
        success = resource.cancel_reservation(reservation_id)
        if success:
            self.reservations[reservation_id]["status"] = "cancelled"
            self.reservations[reservation_id]["cancelled_at"] = datetime.now()
            
            # Update system stats
            self._update_reservation_stats()
            self.last_updated = datetime.now()
        
        return success
    
    def get_reservation(self, reservation_id: str) -> Optional[Dict[str, Any]]:
        """Get a reservation by ID.
        
        Args:
            reservation_id: ID of the reservation to retrieve
            
        Returns:
            Reservation details if found, None otherwise
        """
        return self.reservations.get(reservation_id)
    
    def get_reservations_by_resource(self, resource_id: str) -> List[Dict[str, Any]]:
        """Get all reservations for a specific resource.
        
        Args:
            resource_id: ID of the resource
            
        Returns:
            List of reservation details for the resource
        """
        return [r for r in self.reservations.values() if r["resource_id"] == resource_id]
    
    def get_reservations_by_requester(self, requester_id: str) -> List[Dict[str, Any]]:
        """Get all reservations made by a specific requester.
        
        Args:
            requester_id: ID of the requester
            
        Returns:
            List of reservation details for the requester
        """
        return [r for r in self.reservations.values() if r["requester_id"] == requester_id]
    
    def get_active_reservations(self) -> List[Dict[str, Any]]:
        """Get all active reservations (current or future).
        
        Returns:
            List of active reservation details
        """
        now = datetime.now()
        return [r for r in self.reservations.values() 
                if r["status"] == "confirmed" and r["end_time"] >= now]
    
    # Resource Usage
    
    def start_resource_usage(self, resource_id: str, requester_id: str, usage_amount: int = 1) -> bool:
        """Start using a resource.
        
        Args:
            resource_id: ID of the resource to use
            requester_id: ID of the entity using the resource
            usage_amount: Amount of capacity to use
            
        Returns:
            True if usage was started successfully, False otherwise
        """
        resource = self.get_resource(resource_id)
        if not resource:
            return False
        
        success = resource.start_usage(requester_id, usage_amount)
        if success:
            self._update_system_stats()
            self.last_updated = datetime.now()
        
        return success
    
    def end_resource_usage(self, resource_id: str, requester_id: str, usage_amount: int = 1) -> bool:
        """End using a resource.
        
        Args:
            resource_id: ID of the resource that was being used
            requester_id: ID of the entity that was using the resource
            usage_amount: Amount of capacity to release
            
        Returns:
            True if usage was ended successfully, False otherwise
        """
        resource = self.get_resource(resource_id)
        if not resource:
            return False
        
        success = resource.end_usage(requester_id, usage_amount)
        if success:
            self._update_system_stats()
            self.last_updated = datetime.now()
        
        return success
    
    # Maintenance Management
    
    def schedule_maintenance(self, 
                           resource_id: str,
                           start_time: datetime, 
                           end_time: datetime,
                           maintenance_type: str,
                           description: str = "") -> bool:
        """Schedule maintenance for a resource.
        
        Args:
            resource_id: ID of the resource to schedule maintenance for
            start_time: Start time of the maintenance
            end_time: End time of the maintenance
            maintenance_type: Type of maintenance
            description: Description of the maintenance
            
        Returns:
            True if maintenance was scheduled successfully, False otherwise
        """
        resource = self.get_resource(resource_id)
        if not resource:
            return False
        
        success = resource.schedule_maintenance(
            start_time=start_time,
            end_time=end_time,
            maintenance_type=maintenance_type,
            description=description
        )
        
        if success:
            self.last_updated = datetime.now()
        
        return success
    
    def start_maintenance(self, resource_id: str, maintenance_id: str) -> bool:
        """Start a scheduled maintenance.
        
        Args:
            resource_id: ID of the resource
            maintenance_id: ID of the maintenance to start
            
        Returns:
            True if maintenance was started successfully, False otherwise
        """
        resource = self.get_resource(resource_id)
        if not resource:
            return False
        
        success = resource.start_maintenance(maintenance_id)
        if success:
            self._update_system_stats()
            self.last_updated = datetime.now()
        
        return success
    
    def end_maintenance(self, resource_id: str, maintenance_id: str, notes: str = "") -> bool:
        """End a maintenance session.
        
        Args:
            resource_id: ID of the resource
            maintenance_id: ID of the maintenance to end
            notes: Notes about the completed maintenance
            
        Returns:
            True if maintenance was ended successfully, False otherwise
        """
        resource = self.get_resource(resource_id)
        if not resource:
            return False
        
        success = resource.end_maintenance(maintenance_id, notes)
        if success:
            self._update_system_stats()
            self.last_updated = datetime.now()
        
        return success
    
    # Resource Allocation
    
    def find_available_resources(self, 
                               resource_type: ResourceType,
                               start_time: datetime,
                               end_time: datetime,
                               capacity_needed: int = 1,
                               location: str = None) -> List[Resource]:
        """Find available resources of a specific type during a time period.
        
        Args:
            resource_type: Type of resource needed
            start_time: Start time of the period
            end_time: End time of the period
            capacity_needed: Amount of capacity needed
            location: Optional location filter
            
        Returns:
            List of available Resource objects meeting the criteria
        """
        resources = self.get_resources_by_type(resource_type)
        
        if location:
            resources = [r for r in resources if r.location == location]
        
        available_resources = []
        for resource in resources:
            available_capacity = resource.get_availability(start_time, end_time)
            if available_capacity >= capacity_needed:
                available_resources.append(resource)
        
        return available_resources
    
    def allocate_resource(self, 
                        resource_type: ResourceType,
                        requester_id: str,
                        start_time: datetime,
                        end_time: datetime,
                        capacity_needed: int = 1,
                        location: str = None,
                        notes: str = "") -> Optional[str]:
        """Find and allocate an available resource of a specific type.
        
        Args:
            resource_type: Type of resource needed
            requester_id: ID of the entity requesting the resource
            start_time: Start time of the period
            end_time: End time of the period
            capacity_needed: Amount of capacity needed
            location: Optional location preference
            notes: Additional notes for the reservation
            
        Returns:
            Reservation ID if successful, None if no suitable resource found
        """
        available_resources = self.find_available_resources(
            resource_type=resource_type,
            start_time=start_time,
            end_time=end_time,
            capacity_needed=capacity_needed,
            location=location
        )
        
        if not available_resources:
            return None
        
        # Find the best resource (e.g., the one with the least available capacity that still meets the need)
        best_resource = min(available_resources, 
                           key=lambda r: r.get_availability(start_time, end_time))
        
        return self.create_reservation(
            resource_id=best_resource.resource_id,
            requester_id=requester_id,
            start_time=start_time,
            end_time=end_time,
            usage_amount=capacity_needed,
            notes=notes
        )
    
    # System Statistics
    
    def _update_system_stats(self) -> None:
        """Update system statistics based on current resource states."""
        total_resources = len(self.resources)
        available_resources = len(self.get_resources_by_status(ResourceStatus.AVAILABLE))
        in_use_resources = len(self.get_resources_by_status(ResourceStatus.IN_USE))
        maintenance_resources = len(self.get_resources_by_status(ResourceStatus.MAINTENANCE))
        out_of_service_resources = len(self.get_resources_by_status(ResourceStatus.OUT_OF_SERVICE))
        
        total_capacity = sum(r.capacity for r in self.resources.values())
        used_capacity = sum(r.current_usage for r in self.resources.values())
        
        # Calculate average utilization rate
        now = datetime.now()
        start_time = now - timedelta(hours=24)  # Last 24 hours
        utilization_rates = [r.get_utilization_rate(start_time, now) for r in self.resources.values()]
        avg_utilization = sum(utilization_rates) / len(utilization_rates) if utilization_rates else 0.0
        
        self.system_stats.update({
            "total_resources": total_resources,
            "available_resources": available_resources,
            "in_use_resources": in_use_resources,
            "maintenance_resources": maintenance_resources,
            "out_of_service_resources": out_of_service_resources,
            "total_capacity": total_capacity,
            "used_capacity": used_capacity,
            "average_utilization_rate": avg_utilization
        })
    
    def _update_reservation_stats(self) -> None:
        """Update reservation statistics."""
        now = datetime.now()
        today = now.date()
        
        # Count today's reservations
        today_reservations = [r for r in self.reservations.values() 
                             if r["created_at"].date() == today]
        
        # Count active reservations
        active_reservations = [r for r in self.reservations.values() 
                              if r["status"] == "confirmed" and r["end_time"] >= now]
        
        self.system_stats.update({
            "total_reservations_today": len(today_reservations),
            "active_reservations": len(active_reservations)
        })
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get current system statistics.
        
        Returns:
            Dictionary of system statistics
        """
        self._update_system_stats()
        self._update_reservation_stats()
        return self.system_stats
    
    def record_daily_stats(self) -> None:
        """Record current system statistics for the day."""
        today = datetime.now().date().isoformat()
        self._update_system_stats()
        self._update_reservation_stats()
        self.daily_stats[today] = self.system_stats.copy()
    
    def get_daily_stats(self, date_str: str) -> Optional[Dict[str, Any]]:
        """Get system statistics for a specific day.
        
        Args:
            date_str: Date string in ISO format (YYYY-MM-DD)
            
        Returns:
            Dictionary of system statistics for the day, or None if not found
        """
        return self.daily_stats.get(date_str)
    
    # Data Persistence
    
    def save_to_file(self, filename: str = "resource_allocation_data.json") -> bool:
        """Save the current state to a file.
        
        Args:
            filename: Name of the file to save to
            
        Returns:
            True if successful, False otherwise
        """
        if not self.data_dir:
            return False
        
        filepath = os.path.join(self.data_dir, filename)
        
        try:
            # Convert resources to dictionaries
            resources_dict = {rid: r.to_dict() for rid, r in self.resources.items()}
            
            data = {
                "resources": resources_dict,
                "resource_groups": self.resource_groups,
                "reservations": self.reservations,
                "system_stats": self.system_stats,
                "daily_stats": self.daily_stats,
                "last_updated": self.last_updated.isoformat()
            }
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving data: {e}")
            return False
    
    def load_from_file(self, filename: str = "resource_allocation_data.json") -> bool:
        """Load state from a file.
        
        Args:
            filename: Name of the file to load from
            
        Returns:
            True if successful, False otherwise
        """
        if not self.data_dir:
            return False
        
        filepath = os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            return False
        
        try:
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            # Load resources
            self.resources = {}
            for rid, r_data in data["resources"].items():
                self.resources[rid] = Resource.from_dict(r_data)
            
            # Load other data
            self.resource_groups = data["resource_groups"]
            self.reservations = data["reservations"]
            self.system_stats = data["system_stats"]
            self.daily_stats = data["daily_stats"]
            self.last_updated = datetime.fromisoformat(data["last_updated"])
            
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False