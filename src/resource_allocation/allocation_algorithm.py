from typing import Dict, List, Optional, Any, Set, Tuple, Union, Callable
from datetime import datetime, date, time, timedelta
import heapq
import uuid

from .resource import Resource, ResourceType, ResourceStatus


class AllocationRequest:
    """Represents a request for resource allocation."""
    
    def __init__(self, 
                 request_id: str,
                 resource_type: ResourceType,
                 requester_id: str,
                 start_time: datetime,
                 end_time: datetime,
                 quantity: int = 1,
                 priority: int = 1,  # 1 (lowest) to 10 (highest)
                 requirements: Dict[str, Any] = None,
                 location_preference: str = None):
        """Initialize an allocation request.
        
        Args:
            request_id: Unique identifier for the request
            resource_type: Type of resource requested
            requester_id: ID of the entity making the request
            start_time: When the resource is needed from
            end_time: When the resource will be released
            quantity: Number of resources needed
            priority: Priority of the request (1-10)
            requirements: Specific requirements for the resource
            location_preference: Preferred location for the resource
        """
        self.request_id = request_id
        self.resource_type = resource_type
        self.requester_id = requester_id
        self.start_time = start_time
        self.end_time = end_time
        self.quantity = quantity
        self.priority = priority
        self.requirements = requirements or {}
        self.location_preference = location_preference
        self.creation_time = datetime.now()
        self.status = "pending"  # pending, allocated, rejected, canceled
        self.allocated_resources = []  # List of allocated resource IDs
    
    @property
    def duration(self) -> timedelta:
        """Calculate the duration of the request."""
        return self.end_time - self.start_time
    
    def update_status(self, status: str) -> None:
        """Update the status of the request.
        
        Args:
            status: New status (pending, allocated, rejected, canceled)
        """
        self.status = status
    
    def add_allocated_resource(self, resource_id: str) -> None:
        """Add an allocated resource to the request.
        
        Args:
            resource_id: ID of the allocated resource
        """
        if resource_id not in self.allocated_resources:
            self.allocated_resources.append(resource_id)
    
    def remove_allocated_resource(self, resource_id: str) -> bool:
        """Remove an allocated resource from the request.
        
        Args:
            resource_id: ID of the resource to remove
            
        Returns:
            True if removed, False if not found
        """
        if resource_id in self.allocated_resources:
            self.allocated_resources.remove(resource_id)
            return True
        return False
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the request to a dictionary.
        
        Returns:
            Dictionary representation of the request
        """
        return {
            "request_id": self.request_id,
            "resource_type": self.resource_type.value,
            "requester_id": self.requester_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat(),
            "quantity": self.quantity,
            "priority": self.priority,
            "requirements": self.requirements,
            "location_preference": self.location_preference,
            "creation_time": self.creation_time.isoformat(),
            "status": self.status,
            "allocated_resources": self.allocated_resources
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AllocationRequest':
        """Create an AllocationRequest from a dictionary.
        
        Args:
            data: Dictionary representation of the request
            
        Returns:
            AllocationRequest object
        """
        request = cls(
            request_id=data["request_id"],
            resource_type=ResourceType(data["resource_type"]),
            requester_id=data["requester_id"],
            start_time=datetime.fromisoformat(data["start_time"]),
            end_time=datetime.fromisoformat(data["end_time"]),
            quantity=data["quantity"],
            priority=data["priority"],
            requirements=data["requirements"],
            location_preference=data["location_preference"]
        )
        request.creation_time = datetime.fromisoformat(data["creation_time"])
        request.status = data["status"]
        request.allocated_resources = data["allocated_resources"]
        return request


class ResourceAllocationAlgorithm:
    """Base class for resource allocation algorithms."""
    
    def allocate(self, 
                request: AllocationRequest, 
                available_resources: List[Resource]) -> List[Resource]:
        """Allocate resources for a request.
        
        Args:
            request: The allocation request
            available_resources: List of available resources
            
        Returns:
            List of allocated resources
        """
        raise NotImplementedError("Subclasses must implement this method")


class PriorityBasedAllocation(ResourceAllocationAlgorithm):
    """Allocation algorithm that prioritizes requests based on priority level."""
    
    def allocate(self, 
                request: AllocationRequest, 
                available_resources: List[Resource]) -> List[Resource]:
        """Allocate resources based on request priority.
        
        Args:
            request: The allocation request
            available_resources: List of available resources
            
        Returns:
            List of allocated resources
        """
        # Filter resources by type
        matching_resources = [r for r in available_resources 
                             if r.resource_type == request.resource_type 
                             and r.status == ResourceStatus.AVAILABLE]
        
        # Filter by requirements
        for key, value in request.requirements.items():
            matching_resources = [r for r in matching_resources 
                                if key in r.attributes and r.attributes[key] == value]
        
        # Sort by location preference if specified
        if request.location_preference:
            matching_resources.sort(key=lambda r: r.location != request.location_preference)
        
        # Allocate up to the requested quantity
        return matching_resources[:request.quantity]


class LoadBalancingAllocation(ResourceAllocationAlgorithm):
    """Allocation algorithm that balances load across resources."""
    
    def allocate(self, 
                request: AllocationRequest, 
                available_resources: List[Resource]) -> List[Resource]:
        """Allocate resources to balance load.
        
        Args:
            request: The allocation request
            available_resources: List of available resources
            
        Returns:
            List of allocated resources
        """
        # Filter resources by type
        matching_resources = [r for r in available_resources 
                             if r.resource_type == request.resource_type 
                             and r.status == ResourceStatus.AVAILABLE]
        
        # Filter by requirements
        for key, value in request.requirements.items():
            matching_resources = [r for r in matching_resources 
                                if key in r.attributes and r.attributes[key] == value]
        
        # Sort by utilization rate (ascending)
        matching_resources.sort(key=lambda r: r.get_utilization_rate())
        
        # Allocate up to the requested quantity
        return matching_resources[:request.quantity]


class ProximityBasedAllocation(ResourceAllocationAlgorithm):
    """Allocation algorithm that prioritizes resources close to a specified location."""
    
    def __init__(self, location_distance_func: Callable[[str, str], float]):
        """Initialize the algorithm with a location distance function.
        
        Args:
            location_distance_func: Function that calculates distance between two locations
        """
        self.location_distance_func = location_distance_func
    
    def allocate(self, 
                request: AllocationRequest, 
                available_resources: List[Resource]) -> List[Resource]:
        """Allocate resources based on proximity to preferred location.
        
        Args:
            request: The allocation request
            available_resources: List of available resources
            
        Returns:
            List of allocated resources
        """
        if not request.location_preference:
            # Fall back to priority-based allocation if no location preference
            return PriorityBasedAllocation().allocate(request, available_resources)
        
        # Filter resources by type
        matching_resources = [r for r in available_resources 
                             if r.resource_type == request.resource_type 
                             and r.status == ResourceStatus.AVAILABLE]
        
        # Filter by requirements
        for key, value in request.requirements.items():
            matching_resources = [r for r in matching_resources 
                                if key in r.attributes and r.attributes[key] == value]
        
        # Sort by distance to preferred location
        matching_resources.sort(
            key=lambda r: self.location_distance_func(r.location, request.location_preference)
        )
        
        # Allocate up to the requested quantity
        return matching_resources[:request.quantity]


class OptimalTimeAllocation(ResourceAllocationAlgorithm):
    """Allocation algorithm that optimizes for time-based constraints."""
    
    def allocate(self, 
                request: AllocationRequest, 
                available_resources: List[Resource]) -> List[Resource]:
        """Allocate resources optimizing for time constraints.
        
        Args:
            request: The allocation request
            available_resources: List of available resources
            
        Returns:
            List of allocated resources
        """
        # Filter resources by type
        matching_resources = [r for r in available_resources 
                             if r.resource_type == request.resource_type 
                             and r.status == ResourceStatus.AVAILABLE]
        
        # Filter by requirements
        for key, value in request.requirements.items():
            matching_resources = [r for r in matching_resources 
                                if key in r.attributes and r.attributes[key] == value]
        
        # Check reservation conflicts
        non_conflicting = []
        for resource in matching_resources:
            has_conflict = False
            for reservation in resource.reservations:
                # Check if there's an overlap in time
                if (reservation["start_time"] < request.end_time and 
                    reservation["end_time"] > request.start_time):
                    has_conflict = True
                    break
            
            if not has_conflict:
                non_conflicting.append(resource)
        
        # Sort by availability duration (resources with longer available time first)
        non_conflicting.sort(key=lambda r: sum(
            min(res["end_time"], request.end_time) - max(res["start_time"], request.start_time) 
            for res in r.reservations if res["start_time"] < request.end_time and res["end_time"] > request.start_time
        ), reverse=True)
        
        # Allocate up to the requested quantity
        return non_conflicting[:request.quantity]


class CompositeAllocationAlgorithm(ResourceAllocationAlgorithm):
    """Allocation algorithm that combines multiple strategies with weights."""
    
    def __init__(self, algorithms: List[Tuple[ResourceAllocationAlgorithm, float]]):
        """Initialize with a list of algorithms and their weights.
        
        Args:
            algorithms: List of (algorithm, weight) tuples
        """
        self.algorithms = algorithms
    
    def allocate(self, 
                request: AllocationRequest, 
                available_resources: List[Resource]) -> List[Resource]:
        """Allocate resources using a weighted combination of algorithms.
        
        Args:
            request: The allocation request
            available_resources: List of available resources
            
        Returns:
            List of allocated resources
        """
        # Get candidate allocations from each algorithm
        candidates = {}
        for algorithm, weight in self.algorithms:
            for resource in algorithm.allocate(request, available_resources):
                if resource.id not in candidates:
                    candidates[resource.id] = 0.0
                candidates[resource.id] += weight
        
        # Sort resources by their weighted score
        sorted_resources = sorted(
            [(resource_id, score) for resource_id, score in candidates.items()],
            key=lambda x: x[1],
            reverse=True
        )
        
        # Map back to resource objects
        resource_map = {r.id: r for r in available_resources}
        allocated = [resource_map[resource_id] 
                    for resource_id, _ in sorted_resources[:request.quantity] 
                    if resource_id in resource_map]
        
        return allocated


class ResourceScheduler:
    """Schedules resources based on requests and availability."""
    
    def __init__(self, allocation_algorithm: ResourceAllocationAlgorithm = None):
        """Initialize the scheduler.
        
        Args:
            allocation_algorithm: Algorithm to use for allocation
        """
        self.allocation_algorithm = allocation_algorithm or PriorityBasedAllocation()
        self.pending_requests = []  # List of pending requests
        self.allocated_requests = {}  # Map of request ID to allocated resources
        self.request_queue = []  # Priority queue of requests
    
    def add_request(self, request: AllocationRequest) -> None:
        """Add a request to the scheduler.
        
        Args:
            request: The allocation request to add
        """
        # Add to pending requests
        self.pending_requests.append(request)
        
        # Add to priority queue (negative priority for max-heap behavior)
        heapq.heappush(
            self.request_queue, 
            (-request.priority, request.creation_time.timestamp(), request.request_id)
        )
    
    def process_requests(self, available_resources: List[Resource]) -> Dict[str, List[Resource]]:
        """Process pending requests and allocate resources.
        
        Args:
            available_resources: List of available resources
            
        Returns:
            Dictionary mapping request IDs to allocated resources
        """
        allocations = {}
        
        # Process requests in priority order
        while self.request_queue:
            _, _, request_id = heapq.heappop(self.request_queue)
            
            # Find the request
            request = next((r for r in self.pending_requests if r.request_id == request_id), None)
            if not request or request.status != "pending":
                continue
            
            # Allocate resources
            allocated = self.allocation_algorithm.allocate(request, available_resources)
            
            if len(allocated) >= request.quantity:
                # Successful allocation
                allocations[request_id] = allocated
                request.update_status("allocated")
                
                # Update request with allocated resources
                for resource in allocated:
                    request.add_allocated_resource(resource.id)
                    
                    # Reserve the resource
                    resource.reserve(
                        reservation_id=str(uuid.uuid4()),
                        requester_id=request.requester_id,
                        start_time=request.start_time,
                        end_time=request.end_time,
                        notes=f"Allocated for request {request_id}"
                    )
                    
                    # Remove from available resources
                    available_resources.remove(resource)
            else:
                # Failed allocation - put back in queue with slightly reduced priority
                heapq.heappush(
                    self.request_queue, 
                    (-request.priority + 0.1, request.creation_time.timestamp(), request.request_id)
                )
        
        # Store allocations
        self.allocated_requests.update(allocations)
        
        # Update pending requests
        self.pending_requests = [r for r in self.pending_requests if r.status == "pending"]
        
        return allocations
    
    def cancel_request(self, request_id: str) -> bool:
        """Cancel a pending or allocated request.
        
        Args:
            request_id: ID of the request to cancel
            
        Returns:
            True if canceled, False if not found
        """
        # Find the request
        request = next((r for r in self.pending_requests if r.request_id == request_id), None)
        if not request:
            return False
        
        # Update status
        request.update_status("canceled")
        
        # If allocated, free resources
        if request_id in self.allocated_requests:
            for resource in self.allocated_requests[request_id]:
                # Find and cancel the reservation
                for reservation in resource.reservations:
                    if reservation.get("notes", "").endswith(f"request {request_id}"):
                        resource.cancel_reservation(reservation["reservation_id"])
                        break
            
            # Remove from allocated requests
            del self.allocated_requests[request_id]
        
        return True
    
    def get_request_status(self, request_id: str) -> Optional[str]:
        """Get the status of a request.
        
        Args:
            request_id: ID of the request
            
        Returns:
            Status of the request, or None if not found
        """
        request = next((r for r in self.pending_requests if r.request_id == request_id), None)
        if request:
            return request.status
        return None