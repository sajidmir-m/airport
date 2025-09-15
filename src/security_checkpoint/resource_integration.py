from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
import uuid

from ..resource_allocation.resource_manager import ResourceAllocationManager
from ..resource_allocation.resource import ResourceType, ResourceStatus
from ..resource_allocation.specialized_resources import SecurityLaneResource
from .security_checkpoint_manager import SecurityCheckpointManager
from .security_lane import SecurityLane
from .security_equipment import SecurityEquipment


class SecurityResourceIntegration:
    """Integration between security checkpoint system and resource allocation system."""
    
    def __init__(self, security_manager: SecurityCheckpointManager,
                 resource_manager: ResourceAllocationManager):
        """Initialize the resource integration.
        
        Args:
            security_manager: Security checkpoint manager
            resource_manager: Resource allocation manager
        """
        self.security_manager = security_manager
        self.resource_manager = resource_manager
        self.resource_mapping = {}
    
    def initialize_integration(self) -> Dict[str, Any]:
        """Initialize the integration by registering all security resources.
        
        Returns:
            Status of initialization
        """
        # Get all checkpoints
        checkpoints = self.security_manager.get_all_checkpoints()
        
        # Initialize counters
        registered_lanes = 0
        registered_equipment = 0
        
        # Process each checkpoint
        for checkpoint in checkpoints:
            # Get lanes for the checkpoint
            lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint.id)
            
            # Register each lane as a resource
            for lane in lanes:
                resource_id = self._register_lane_resource(lane, checkpoint)
                if resource_id:
                    registered_lanes += 1
            
            # Get equipment for the checkpoint
            equipment_list = self.security_manager.get_equipment_by_checkpoint(checkpoint.id)
            
            # Register each equipment as a resource
            for equipment in equipment_list:
                resource_id = self._register_equipment_resource(equipment, checkpoint)
                if resource_id:
                    registered_equipment += 1
        
        return {
            "status": "success",
            "registered_lanes": registered_lanes,
            "registered_equipment": registered_equipment,
            "timestamp": datetime.now().isoformat()
        }
    
    def _register_lane_resource(self, lane: SecurityLane, checkpoint: Any) -> Optional[str]:
        """Register a security lane as a resource.
        
        Args:
            lane: Security lane
            checkpoint: Security checkpoint
            
        Returns:
            Resource ID if successful, None otherwise
        """
        # Check if lane is already registered
        if f"lane_{lane.id}" in self.resource_mapping:
            return self.resource_mapping[f"lane_{lane.id}"]
        
        # Create resource attributes
        attributes = {
            "security_lane_id": lane.id,
            "lane_number": lane.lane_number,
            "lane_type": lane.lane_type,
            "checkpoint_id": checkpoint.id,
            "checkpoint_name": checkpoint.name,
            "terminal": checkpoint.terminal,
            "location": checkpoint.location
        }
        
        # Map lane status to resource status
        status_mapping = {
            "open": ResourceStatus.AVAILABLE,
            "closed": ResourceStatus.UNAVAILABLE,
            "maintenance": ResourceStatus.MAINTENANCE
        }
        
        resource_status = status_mapping.get(lane.status, ResourceStatus.UNAVAILABLE)
        
        # Create the resource
        resource = SecurityLaneResource(
            resource_id=str(uuid.uuid4()),
            name=f"Security Lane {lane.lane_number} - {checkpoint.name}",
            location=checkpoint.location,
            status=resource_status,
            lane_type=lane.lane_type,
            checkpoint_id=checkpoint.id,
            lane_id=lane.id
        )
        
        # Register with resource manager
        resource_id = self.resource_manager.register_resource(resource)
        
        # Store mapping
        self.resource_mapping[f"lane_{lane.id}"] = resource_id
        
        return resource_id
    
    def _register_equipment_resource(self, equipment: SecurityEquipment, checkpoint: Any) -> Optional[str]:
        """Register security equipment as a resource.
        
        Args:
            equipment: Security equipment
            checkpoint: Security checkpoint
            
        Returns:
            Resource ID if successful, None otherwise
        """
        # Check if equipment is already registered
        if f"equipment_{equipment.id}" in self.resource_mapping:
            return self.resource_mapping[f"equipment_{equipment.id}"]
        
        # Create resource attributes
        attributes = {
            "security_equipment_id": equipment.id,
            "equipment_type": equipment.equipment_type,
            "model": equipment.model,
            "serial_number": equipment.serial_number if hasattr(equipment, 'serial_number') else None,
            "checkpoint_id": checkpoint.id,
            "checkpoint_name": checkpoint.name,
            "lane_id": equipment.lane_id if hasattr(equipment, 'lane_id') else None
        }
        
        # Map equipment status to resource status
        status_mapping = {
            "operational": ResourceStatus.AVAILABLE,
            "non_operational": ResourceStatus.UNAVAILABLE,
            "maintenance": ResourceStatus.MAINTENANCE
        }
        
        resource_status = status_mapping.get(equipment.status, ResourceStatus.UNAVAILABLE)
        
        # Determine resource type based on equipment type
        resource_type = ResourceType.EQUIPMENT
        
        # Create the resource
        resource_id = self.resource_manager.create_resource(
            name=f"{equipment.equipment_type} - {equipment.model}",
            resource_type=resource_type,
            location=checkpoint.location,
            status=resource_status,
            attributes=attributes
        )
        
        # Store mapping
        self.resource_mapping[f"equipment_{equipment.id}"] = resource_id
        
        return resource_id
    
    def sync_lane_status(self, lane_id: str) -> Dict[str, Any]:
        """Synchronize lane status between systems.
        
        Args:
            lane_id: ID of the security lane
            
        Returns:
            Status of synchronization
        """
        # Get the lane
        lane = self.security_manager.get_lane_by_id(lane_id)
        if not lane:
            return {"error": "Lane not found"}
        
        # Check if lane is registered
        resource_id = self.resource_mapping.get(f"lane_{lane_id}")
        if not resource_id:
            # Try to register the lane
            checkpoint = self.security_manager.get_checkpoint_by_id(lane.checkpoint_id)
            if not checkpoint:
                return {"error": "Checkpoint not found"}
            
            resource_id = self._register_lane_resource(lane, checkpoint)
            if not resource_id:
                return {"error": "Failed to register lane"}
        
        # Map lane status to resource status
        status_mapping = {
            "open": ResourceStatus.AVAILABLE,
            "closed": ResourceStatus.UNAVAILABLE,
            "maintenance": ResourceStatus.MAINTENANCE
        }
        
        resource_status = status_mapping.get(lane.status, ResourceStatus.UNAVAILABLE)
        
        # Update resource status
        self.resource_manager.update_resource_status(resource_id, resource_status)
        
        return {
            "status": "success",
            "lane_id": lane_id,
            "resource_id": resource_id,
            "resource_status": resource_status.name
        }
    
    def sync_equipment_status(self, equipment_id: str) -> Dict[str, Any]:
        """Synchronize equipment status between systems.
        
        Args:
            equipment_id: ID of the security equipment
            
        Returns:
            Status of synchronization
        """
        # Get the equipment
        equipment = self.security_manager.get_equipment_by_id(equipment_id)
        if not equipment:
            return {"error": "Equipment not found"}
        
        # Check if equipment is registered
        resource_id = self.resource_mapping.get(f"equipment_{equipment_id}")
        if not resource_id:
            # Try to register the equipment
            checkpoint = self.security_manager.get_checkpoint_by_id(equipment.checkpoint_id)
            if not checkpoint:
                return {"error": "Checkpoint not found"}
            
            resource_id = self._register_equipment_resource(equipment, checkpoint)
            if not resource_id:
                return {"error": "Failed to register equipment"}
        
        # Map equipment status to resource status
        status_mapping = {
            "operational": ResourceStatus.AVAILABLE,
            "non_operational": ResourceStatus.UNAVAILABLE,
            "maintenance": ResourceStatus.MAINTENANCE
        }
        
        resource_status = status_mapping.get(equipment.status, ResourceStatus.UNAVAILABLE)
        
        # Update resource status
        self.resource_manager.update_resource_status(resource_id, resource_status)
        
        return {
            "status": "success",
            "equipment_id": equipment_id,
            "resource_id": resource_id,
            "resource_status": resource_status.name
        }
    
    def allocate_lane_for_peak_hours(self, checkpoint_id: str, 
                                   start_time: datetime,
                                   end_time: datetime,
                                   lane_type: str = None) -> Dict[str, Any]:
        """Allocate security lanes for peak hours.
        
        Args:
            checkpoint_id: ID of the checkpoint
            start_time: Start time for allocation
            end_time: End time for allocation
            lane_type: Type of lane to allocate (optional)
            
        Returns:
            Allocation result
        """
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        
        # Filter by lane type if specified
        if lane_type:
            lanes = [lane for lane in lanes if lane.lane_type == lane_type]
        
        # Get resource IDs for lanes
        lane_resource_ids = []
        for lane in lanes:
            resource_id = self.resource_mapping.get(f"lane_{lane.id}")
            if resource_id:
                lane_resource_ids.append(resource_id)
        
        if not lane_resource_ids:
            return {"error": "No registered lanes found"}
        
        # Create allocation request
        allocation_request = {
            "resource_type": ResourceType.SECURITY_LANE,
            "count": len(lane_resource_ids),
            "start_time": start_time,
            "end_time": end_time,
            "priority": "high",
            "attributes": {
                "checkpoint_id": checkpoint_id,
                "terminal": checkpoint.terminal,
                "lane_type": lane_type
            }
        }
        
        # Request allocation
        allocation_result = self.resource_manager.allocate_resources(allocation_request)
        
        # Process allocation result
        if "error" in allocation_result:
            return allocation_result
        
        # Update lane statuses based on allocation
        allocated_lanes = []
        for resource_id in allocation_result["allocated_resources"]:
            # Find lane ID from resource mapping
            lane_id = None
            for key, value in self.resource_mapping.items():
                if value == resource_id and key.startswith("lane_"):
                    lane_id = key[5:]  # Remove "lane_" prefix
                    break
            
            if lane_id:
                # Update lane status to open
                self.security_manager.update_lane_status(lane_id, "open")
                allocated_lanes.append(lane_id)
        
        return {
            "status": "success",
            "checkpoint_id": checkpoint_id,
            "allocated_lanes": allocated_lanes,
            "allocation_id": allocation_result["allocation_id"],
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat()
        }
    
    def schedule_equipment_maintenance(self, equipment_id: str,
                                     start_time: datetime,
                                     end_time: datetime) -> Dict[str, Any]:
        """Schedule maintenance for security equipment.
        
        Args:
            equipment_id: ID of the security equipment
            start_time: Start time for maintenance
            end_time: End time for maintenance
            
        Returns:
            Maintenance schedule result
        """
        # Get the equipment
        equipment = self.security_manager.get_equipment_by_id(equipment_id)
        if not equipment:
            return {"error": "Equipment not found"}
        
        # Check if equipment is registered
        resource_id = self.resource_mapping.get(f"equipment_{equipment_id}")
        if not resource_id:
            # Try to register the equipment
            checkpoint = self.security_manager.get_checkpoint_by_id(equipment.checkpoint_id)
            if not checkpoint:
                return {"error": "Checkpoint not found"}
            
            resource_id = self._register_equipment_resource(equipment, checkpoint)
            if not resource_id:
                return {"error": "Failed to register equipment"}
        
        # Schedule maintenance in resource manager
        maintenance_result = self.resource_manager.schedule_maintenance(
            resource_id, start_time, end_time
        )
        
        if "error" in maintenance_result:
            return maintenance_result
        
        # Update equipment status in security manager
        self.security_manager.update_equipment_status(equipment_id, "maintenance")
        
        return {
            "status": "success",
            "equipment_id": equipment_id,
            "resource_id": resource_id,
            "maintenance_id": maintenance_result["maintenance_id"],
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat()
        }
    
    def get_resource_utilization(self, checkpoint_id: str,
                              start_time: datetime = None,
                              end_time: datetime = None) -> Dict[str, Any]:
        """Get resource utilization for a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            start_time: Start time for utilization period (optional)
            end_time: End time for utilization period (optional)
            
        Returns:
            Resource utilization data
        """
        # Get the checkpoint
        checkpoint = self.security_manager.get_checkpoint_by_id(checkpoint_id)
        if not checkpoint:
            return {"error": "Checkpoint not found"}
        
        # Set default time range if not provided
        if not start_time:
            start_time = datetime.now() - timedelta(days=1)
        if not end_time:
            end_time = datetime.now()
        
        # Get lanes for the checkpoint
        lanes = self.security_manager.get_lanes_by_checkpoint(checkpoint_id)
        
        # Get equipment for the checkpoint
        equipment_list = self.security_manager.get_equipment_by_checkpoint(checkpoint_id)
        
        # Initialize utilization data
        utilization_data = {
            "checkpoint_id": checkpoint_id,
            "checkpoint_name": checkpoint.name,
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "lanes": {},
            "equipment": {},
            "overall_utilization": 0.0,
            "timestamp": datetime.now().isoformat()
        }
        
        # Get lane utilization
        total_lane_utilization = 0.0
        lane_count = 0
        
        for lane in lanes:
            resource_id = self.resource_mapping.get(f"lane_{lane.id}")
            if resource_id:
                # Get resource utilization
                utilization = self.resource_manager.get_resource_utilization(
                    resource_id, start_time, end_time
                )
                
                if "error" not in utilization:
                    utilization_data["lanes"][lane.id] = {
                        "lane_id": lane.id,
                        "lane_number": lane.lane_number,
                        "lane_type": lane.lane_type,
                        "utilization_rate": utilization["utilization_rate"],
                        "total_time": utilization["total_time"],
                        "used_time": utilization["used_time"]
                    }
                    
                    total_lane_utilization += utilization["utilization_rate"]
                    lane_count += 1
        
        # Get equipment utilization
        total_equipment_utilization = 0.0
        equipment_count = 0
        
        for equipment in equipment_list:
            resource_id = self.resource_mapping.get(f"equipment_{equipment.id}")
            if resource_id:
                # Get resource utilization
                utilization = self.resource_manager.get_resource_utilization(
                    resource_id, start_time, end_time
                )
                
                if "error" not in utilization:
                    utilization_data["equipment"][equipment.id] = {
                        "equipment_id": equipment.id,
                        "equipment_type": equipment.equipment_type,
                        "model": equipment.model,
                        "utilization_rate": utilization["utilization_rate"],
                        "total_time": utilization["total_time"],
                        "used_time": utilization["used_time"]
                    }
                    
                    total_equipment_utilization += utilization["utilization_rate"]
                    equipment_count += 1
        
        # Calculate overall utilization
        if lane_count > 0 and equipment_count > 0:
            utilization_data["overall_utilization"] = (
                total_lane_utilization / lane_count * 0.7 +  # Weight lanes more
                total_equipment_utilization / equipment_count * 0.3
            )
        elif lane_count > 0:
            utilization_data["overall_utilization"] = total_lane_utilization / lane_count
        elif equipment_count > 0:
            utilization_data["overall_utilization"] = total_equipment_utilization / equipment_count
        
        return utilization_data