from typing import Dict, List, Optional, Any, Set, Tuple
from datetime import datetime, date, time, timedelta
import json
import os
import uuid

from .checkpoint import Checkpoint, CheckpointStatus
from .security_lane import SecurityLane, LaneStatus, LaneType
from .security_officer import SecurityOfficer, OfficerRole, OfficerStatus
from .security_equipment import SecurityEquipment, EquipmentType, EquipmentStatus
from .security_event import (
    SecurityEvent, SecurityEventType, PassengerScreening, BaggageScreening,
    ScreeningType, ScreeningResult, BaggageScreeningResult
)


class SecurityCheckpointManager:
    """Main manager class for airport security checkpoint operations."""
    
    def __init__(self, data_dir: str = ""):
        """Initialize the security checkpoint manager.
        
        Args:
            data_dir: Directory for storing security checkpoint data
        """
        self.data_dir = data_dir
        
        # Create data directory if it doesn't exist
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        # Data stores
        self.checkpoints: Dict[str, Checkpoint] = {}
        self.lanes: Dict[str, SecurityLane] = {}
        self.officers: Dict[str, SecurityOfficer] = {}
        self.equipment: Dict[str, SecurityEquipment] = {}
        self.events: Dict[str, SecurityEvent] = {}
        self.passenger_screenings: Dict[str, PassengerScreening] = {}
        self.baggage_screenings: Dict[str, BaggageScreening] = {}
        
        # System statistics
        self.system_stats = {
            "passengers_processed_today": 0,
            "baggage_processed_today": 0,
            "prohibited_items_found_today": 0,
            "average_wait_time": 0.0,  # in minutes
            "total_wait_time": 0.0,  # in minutes
            "wait_time_samples": 0,
            "incidents_today": 0,
            "open_lanes": 0,
            "officers_on_duty": 0
        }
            
    def get_all_checkpoints(self) -> List[Checkpoint]:
        """Get all security checkpoints.
        
        Returns:
            List of all security checkpoints
        """
        return list(self.checkpoints.values())
        
        # Daily statistics history
        self.daily_stats: Dict[str, Dict[str, Any]] = {}
        
        # Last system update
        self.last_updated = datetime.now()
    
    # Checkpoint Management
    
    def create_checkpoint(self, location: str, terminal: str, 
                         status: CheckpointStatus = CheckpointStatus.CLOSED) -> Checkpoint:
        """Create a new security checkpoint.
        
        Args:
            location: Location description of the checkpoint
            terminal: Terminal where the checkpoint is located
            status: Initial status of the checkpoint
            
        Returns:
            Newly created Checkpoint object
        """
        checkpoint = Checkpoint(location=location, terminal=terminal, status=status)
        self.checkpoints[checkpoint.checkpoint_id] = checkpoint
        self.last_updated = datetime.now()
        return checkpoint
    
    def get_checkpoint(self, checkpoint_id: str) -> Optional[Checkpoint]:
        """Get a checkpoint by ID.
        
        Args:
            checkpoint_id: ID of the checkpoint to retrieve
            
        Returns:
            Checkpoint object if found, None otherwise
        """
        return self.checkpoints.get(checkpoint_id)
    
    def get_checkpoints_by_terminal(self, terminal: str) -> List[Checkpoint]:
        """Get all checkpoints in a specific terminal.
        
        Args:
            terminal: Terminal to filter by
            
        Returns:
            List of Checkpoint objects in the terminal
        """
        return [cp for cp in self.checkpoints.values() if cp.terminal == terminal]
    
    def get_checkpoints_by_status(self, status: CheckpointStatus) -> List[Checkpoint]:
        """Get all checkpoints with a specific status.
        
        Args:
            status: Status to filter by
            
        Returns:
            List of Checkpoint objects with the specified status
        """
        return [cp for cp in self.checkpoints.values() if cp.status == status]
    
    def update_checkpoint_status(self, checkpoint_id: str, 
                                status: CheckpointStatus, reason: str = "") -> bool:
        """Update the status of a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to update
            status: New status to set
            reason: Reason for the status change
            
        Returns:
            True if successful, False if checkpoint not found
        """
        checkpoint = self.get_checkpoint(checkpoint_id)
        if not checkpoint:
            return False
        
        checkpoint.update_status(status, reason)
        self.last_updated = datetime.now()
        return True
    
    # Lane Management
    
    def create_lane(self, checkpoint_id: str, lane_number: str, 
                   lane_type: LaneType = LaneType.STANDARD) -> Optional[SecurityLane]:
        """Create a new security lane in a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to add the lane to
            lane_number: Lane number or identifier
            lane_type: Type of security lane
            
        Returns:
            Newly created SecurityLane object, or None if checkpoint not found
        """
        checkpoint = self.get_checkpoint(checkpoint_id)
        if not checkpoint:
            return None
        
        lane = SecurityLane(lane_number=lane_number, checkpoint_id=checkpoint_id, lane_type=lane_type)
        self.lanes[lane.lane_id] = lane
        checkpoint.add_lane(lane.lane_id)
        self.last_updated = datetime.now()
        return lane
    
    def get_lane(self, lane_id: str) -> Optional[SecurityLane]:
        """Get a security lane by ID.
        
        Args:
            lane_id: ID of the lane to retrieve
            
        Returns:
            SecurityLane object if found, None otherwise
        """
        return self.lanes.get(lane_id)
    
    def get_lanes_by_checkpoint(self, checkpoint_id: str) -> List[SecurityLane]:
        """Get all lanes in a specific checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to filter by
            
        Returns:
            List of SecurityLane objects in the checkpoint
        """
        return [lane for lane in self.lanes.values() if lane.checkpoint_id == checkpoint_id]
    
    def get_lanes_by_status(self, status: LaneStatus) -> List[SecurityLane]:
        """Get all lanes with a specific status.
        
        Args:
            status: Status to filter by
            
        Returns:
            List of SecurityLane objects with the specified status
        """
        return [lane for lane in self.lanes.values() if lane.status == status]
    
    def get_lanes_by_type(self, lane_type: LaneType) -> List[SecurityLane]:
        """Get all lanes of a specific type.
        
        Args:
            lane_type: Type to filter by
            
        Returns:
            List of SecurityLane objects of the specified type
        """
        return [lane for lane in self.lanes.values() if lane.lane_type == lane_type]
    
    def update_lane_status(self, lane_id: str, status: LaneStatus, reason: str = "") -> bool:
        """Update the status of a security lane.
        
        Args:
            lane_id: ID of the lane to update
            status: New status to set
            reason: Reason for the status change
            
        Returns:
            True if successful, False if lane not found
        """
        lane = self.get_lane(lane_id)
        if not lane:
            return False
        
        lane.update_status(status, reason)
        
        # Update system stats for open lanes
        self._update_open_lanes_count()
        
        self.last_updated = datetime.now()
        return True
    
    def open_lane(self, lane_id: str, reason: str = "") -> bool:
        """Open a security lane.
        
        Args:
            lane_id: ID of the lane to open
            reason: Reason for opening the lane
            
        Returns:
            True if successful, False if lane not found or couldn't be opened
        """
        lane = self.get_lane(lane_id)
        if not lane:
            return False
        
        result = lane.open_lane(reason)
        
        # Update system stats for open lanes
        if result:
            self._update_open_lanes_count()
        
        self.last_updated = datetime.now()
        return result
    
    def close_lane(self, lane_id: str, reason: str = "") -> bool:
        """Close a security lane.
        
        Args:
            lane_id: ID of the lane to close
            reason: Reason for closing the lane
            
        Returns:
            True if successful, False if lane not found
        """
        lane = self.get_lane(lane_id)
        if not lane:
            return False
        
        lane.close_lane(reason)
        
        # Update system stats for open lanes
        self._update_open_lanes_count()
        
        self.last_updated = datetime.now()
        return True
    
    # Officer Management
    
    def register_officer(self, first_name: str, last_name: str, badge_number: str, 
                        role: OfficerRole = OfficerRole.SCREENER) -> SecurityOfficer:
        """Register a new security officer.
        
        Args:
            first_name: Officer's first name
            last_name: Officer's last name
            badge_number: Officer's badge number
            role: Officer's role
            
        Returns:
            Newly created SecurityOfficer object
        """
        officer = SecurityOfficer(first_name=first_name, last_name=last_name, 
                                badge_number=badge_number, role=role)
        self.officers[officer.officer_id] = officer
        self.last_updated = datetime.now()
        return officer
    
    def get_officer(self, officer_id: str) -> Optional[SecurityOfficer]:
        """Get a security officer by ID.
        
        Args:
            officer_id: ID of the officer to retrieve
            
        Returns:
            SecurityOfficer object if found, None otherwise
        """
        return self.officers.get(officer_id)
    
    def get_officer_by_badge(self, badge_number: str) -> Optional[SecurityOfficer]:
        """Get a security officer by badge number.
        
        Args:
            badge_number: Badge number to search for
            
        Returns:
            SecurityOfficer object if found, None otherwise
        """
        for officer in self.officers.values():
            if officer.badge_number == badge_number:
                return officer
        return None
    
    def get_officers_by_status(self, status: OfficerStatus) -> List[SecurityOfficer]:
        """Get all officers with a specific status.
        
        Args:
            status: Status to filter by
            
        Returns:
            List of SecurityOfficer objects with the specified status
        """
        return [officer for officer in self.officers.values() if officer.status == status]
    
    def get_officers_by_role(self, role: OfficerRole) -> List[SecurityOfficer]:
        """Get all officers with a specific role.
        
        Args:
            role: Role to filter by
            
        Returns:
            List of SecurityOfficer objects with the specified role
        """
        return [officer for officer in self.officers.values() if officer.role == role]
    
    def get_officers_by_checkpoint(self, checkpoint_id: str) -> List[SecurityOfficer]:
        """Get all officers assigned to a specific checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to filter by
            
        Returns:
            List of SecurityOfficer objects assigned to the checkpoint
        """
        return [officer for officer in self.officers.values() 
                if officer.assigned_checkpoint == checkpoint_id]
    
    def get_officers_by_lane(self, lane_id: str) -> List[SecurityOfficer]:
        """Get all officers assigned to a specific lane.
        
        Args:
            lane_id: ID of the lane to filter by
            
        Returns:
            List of SecurityOfficer objects assigned to the lane
        """
        return [officer for officer in self.officers.values() 
                if officer.assigned_lane == lane_id]
    
    def update_officer_status(self, officer_id: str, status: OfficerStatus, 
                             reason: str = "") -> bool:
        """Update the status of a security officer.
        
        Args:
            officer_id: ID of the officer to update
            status: New status to set
            reason: Reason for the status change
            
        Returns:
            True if successful, False if officer not found
        """
        officer = self.get_officer(officer_id)
        if not officer:
            return False
        
        officer.update_status(status, reason)
        
        # Update system stats for officers on duty
        self._update_officers_on_duty_count()
        
        self.last_updated = datetime.now()
        return True
    
    def assign_officer_to_checkpoint(self, officer_id: str, checkpoint_id: str) -> bool:
        """Assign an officer to a checkpoint.
        
        Args:
            officer_id: ID of the officer to assign
            checkpoint_id: ID of the checkpoint to assign to
            
        Returns:
            True if successful, False if officer or checkpoint not found
        """
        officer = self.get_officer(officer_id)
        checkpoint = self.get_checkpoint(checkpoint_id)
        
        if not officer or not checkpoint:
            return False
        
        officer.assign_to_checkpoint(checkpoint_id)
        checkpoint.add_officer(officer_id)
        self.last_updated = datetime.now()
        return True
    
    def assign_officer_to_lane(self, officer_id: str, lane_id: str) -> bool:
        """Assign an officer to a security lane.
        
        Args:
            officer_id: ID of the officer to assign
            lane_id: ID of the lane to assign to
            
        Returns:
            True if successful, False if officer or lane not found
        """
        officer = self.get_officer(officer_id)
        lane = self.get_lane(lane_id)
        
        if not officer or not lane:
            return False
        
        officer.assign_to_lane(lane_id)
        lane.assign_officer(officer_id)
        self.last_updated = datetime.now()
        return True
    
    def start_officer_shift(self, officer_id: str, checkpoint_id: Optional[str] = None, 
                           lane_id: Optional[str] = None) -> bool:
        """Start a shift for a security officer.
        
        Args:
            officer_id: ID of the officer
            checkpoint_id: ID of the checkpoint to assign to (optional)
            lane_id: ID of the lane to assign to (optional)
            
        Returns:
            True if successful, False if officer not found
        """
        officer = self.get_officer(officer_id)
        if not officer:
            return False
        
        # If checkpoint_id is provided, verify it exists
        if checkpoint_id and not self.get_checkpoint(checkpoint_id):
            return False
        
        # If lane_id is provided, verify it exists
        if lane_id and not self.get_lane(lane_id):
            return False
        
        officer.start_shift(checkpoint_id, lane_id)
        
        # If checkpoint_id is provided, add officer to checkpoint
        if checkpoint_id:
            checkpoint = self.get_checkpoint(checkpoint_id)
            checkpoint.add_officer(officer_id)
        
        # If lane_id is provided, add officer to lane
        if lane_id:
            lane = self.get_lane(lane_id)
            lane.assign_officer(officer_id)
        
        # Update system stats for officers on duty
        self._update_officers_on_duty_count()
        
        self.last_updated = datetime.now()
        return True
    
    def end_officer_shift(self, officer_id: str) -> bool:
        """End a shift for a security officer.
        
        Args:
            officer_id: ID of the officer
            
        Returns:
            True if successful, False if officer not found
        """
        officer = self.get_officer(officer_id)
        if not officer:
            return False
        
        # If officer is assigned to a lane, remove from lane
        if officer.assigned_lane:
            lane = self.get_lane(officer.assigned_lane)
            if lane:
                lane.remove_officer(officer_id)
        
        officer.end_shift()
        
        # Update system stats for officers on duty
        self._update_officers_on_duty_count()
        
        self.last_updated = datetime.now()
        return True
    
    # Equipment Management
    
    def register_equipment(self, equipment_type: EquipmentType, model: str, 
                          serial_number: str, manufacturer: str) -> SecurityEquipment:
        """Register new security equipment.
        
        Args:
            equipment_type: Type of security equipment
            model: Equipment model name/number
            serial_number: Equipment serial number
            manufacturer: Equipment manufacturer
            
        Returns:
            Newly created SecurityEquipment object
        """
        equipment = SecurityEquipment(equipment_type=equipment_type, model=model, 
                                    serial_number=serial_number, manufacturer=manufacturer)
        self.equipment[equipment.equipment_id] = equipment
        self.last_updated = datetime.now()
        return equipment
    
    def get_equipment(self, equipment_id: str) -> Optional[SecurityEquipment]:
        """Get security equipment by ID.
        
        Args:
            equipment_id: ID of the equipment to retrieve
            
        Returns:
            SecurityEquipment object if found, None otherwise
        """
        return self.equipment.get(equipment_id)
    
    def get_equipment_by_serial(self, serial_number: str) -> Optional[SecurityEquipment]:
        """Get security equipment by serial number.
        
        Args:
            serial_number: Serial number to search for
            
        Returns:
            SecurityEquipment object if found, None otherwise
        """
        for equipment in self.equipment.values():
            if equipment.serial_number == serial_number:
                return equipment
        return None
    
    def get_equipment_by_type(self, equipment_type: EquipmentType) -> List[SecurityEquipment]:
        """Get all equipment of a specific type.
        
        Args:
            equipment_type: Type to filter by
            
        Returns:
            List of SecurityEquipment objects of the specified type
        """
        return [equip for equip in self.equipment.values() if equip.equipment_type == equipment_type]
    
    def get_equipment_by_status(self, status: EquipmentStatus) -> List[SecurityEquipment]:
        """Get all equipment with a specific status.
        
        Args:
            status: Status to filter by
            
        Returns:
            List of SecurityEquipment objects with the specified status
        """
        return [equip for equip in self.equipment.values() if equip.status == status]
    
    def get_equipment_by_checkpoint(self, checkpoint_id: str) -> List[SecurityEquipment]:
        """Get all equipment assigned to a specific checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to filter by
            
        Returns:
            List of SecurityEquipment objects assigned to the checkpoint
        """
        return [equip for equip in self.equipment.values() 
                if equip.checkpoint_id == checkpoint_id]
    
    def get_equipment_by_lane(self, lane_id: str) -> List[SecurityEquipment]:
        """Get all equipment assigned to a specific lane.
        
        Args:
            lane_id: ID of the lane to filter by
            
        Returns:
            List of SecurityEquipment objects assigned to the lane
        """
        return [equip for equip in self.equipment.values() 
                if equip.lane_id == lane_id]
    
    def update_equipment_status(self, equipment_id: str, status: EquipmentStatus, 
                              reason: str = "") -> bool:
        """Update the status of security equipment.
        
        Args:
            equipment_id: ID of the equipment to update
            status: New status to set
            reason: Reason for the status change
            
        Returns:
            True if successful, False if equipment not found
        """
        equipment = self.get_equipment(equipment_id)
        if not equipment:
            return False
        
        equipment.update_status(status, reason)
        self.last_updated = datetime.now()
        return True
    
    def assign_equipment_to_checkpoint(self, equipment_id: str, checkpoint_id: str) -> bool:
        """Assign equipment to a checkpoint.
        
        Args:
            equipment_id: ID of the equipment to assign
            checkpoint_id: ID of the checkpoint to assign to
            
        Returns:
            True if successful, False if equipment or checkpoint not found
        """
        equipment = self.get_equipment(equipment_id)
        checkpoint = self.get_checkpoint(checkpoint_id)
        
        if not equipment or not checkpoint:
            return False
        
        equipment.assign_to_checkpoint(checkpoint_id)
        checkpoint.add_equipment(equipment_id)
        self.last_updated = datetime.now()
        return True
    
    def assign_equipment_to_lane(self, equipment_id: str, lane_id: str) -> bool:
        """Assign equipment to a security lane.
        
        Args:
            equipment_id: ID of the equipment to assign
            lane_id: ID of the lane to assign to
            
        Returns:
            True if successful, False if equipment or lane not found
        """
        equipment = self.get_equipment(equipment_id)
        lane = self.get_lane(lane_id)
        
        if not equipment or not lane:
            return False
        
        equipment.assign_to_lane(lane_id)
        lane.add_equipment(equipment_id)
        self.last_updated = datetime.now()
        return True
    
    # Security Event Management
    
    def create_security_event(self, event_type: SecurityEventType, checkpoint_id: str, 
                             lane_id: Optional[str] = None, 
                             severity: str = "low") -> SecurityEvent:
        """Create a new security event.
        
        Args:
            event_type: Type of security event
            checkpoint_id: ID of the checkpoint where the event occurred
            lane_id: ID of the lane where the event occurred (optional)
            severity: Severity level of the event
            
        Returns:
            Newly created SecurityEvent object
        """
        event = SecurityEvent(event_type=event_type, checkpoint_id=checkpoint_id, 
                            lane_id=lane_id, severity=severity)
        self.events[event.event_id] = event
        
        # Update system stats for incidents
        if severity in ["medium", "high"]:
            self.system_stats["incidents_today"] += 1
        
        self.last_updated = datetime.now()
        return event
    
    def get_security_event(self, event_id: str) -> Optional[SecurityEvent]:
        """Get a security event by ID.
        
        Args:
            event_id: ID of the event to retrieve
            
        Returns:
            SecurityEvent object if found, None otherwise
        """
        return self.events.get(event_id)
    
    def get_security_events_by_type(self, event_type: SecurityEventType) -> List[SecurityEvent]:
        """Get all security events of a specific type.
        
        Args:
            event_type: Type to filter by
            
        Returns:
            List of SecurityEvent objects of the specified type
        """
        return [event for event in self.events.values() if event.event_type == event_type]
    
    def get_security_events_by_checkpoint(self, checkpoint_id: str) -> List[SecurityEvent]:
        """Get all security events at a specific checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to filter by
            
        Returns:
            List of SecurityEvent objects at the checkpoint
        """
        return [event for event in self.events.values() 
                if event.checkpoint_id == checkpoint_id]
    
    def get_security_events_by_status(self, status: str) -> List[SecurityEvent]:
        """Get all security events with a specific status.
        
        Args:
            status: Status to filter by (open, in_progress, resolved, closed)
            
        Returns:
            List of SecurityEvent objects with the specified status
        """
        return [event for event in self.events.values() if event.status == status]
    
    def get_security_events_by_severity(self, severity: str) -> List[SecurityEvent]:
        """Get all security events with a specific severity.
        
        Args:
            severity: Severity to filter by (low, medium, high)
            
        Returns:
            List of SecurityEvent objects with the specified severity
        """
        return [event for event in self.events.values() if event.severity == severity]
    
    def get_security_events_by_date_range(self, start_date: datetime, 
                                        end_date: datetime) -> List[SecurityEvent]:
        """Get all security events within a date range.
        
        Args:
            start_date: Start date of the range
            end_date: End date of the range
            
        Returns:
            List of SecurityEvent objects within the date range
        """
        return [event for event in self.events.values() 
                if start_date <= event.timestamp <= end_date]
    
    def update_security_event_status(self, event_id: str, status: str, 
                                   note: str = "") -> bool:
        """Update the status of a security event.
        
        Args:
            event_id: ID of the event to update
            status: New status to set
            note: Note about the status change
            
        Returns:
            True if successful, False if event not found
        """
        event = self.get_security_event(event_id)
        if not event:
            return False
        
        event.update_status(status, note)
        self.last_updated = datetime.now()
        return True
    
    def resolve_security_event(self, event_id: str, resolution: str) -> bool:
        """Resolve a security event.
        
        Args:
            event_id: ID of the event to resolve
            resolution: Description of how the event was resolved
            
        Returns:
            True if successful, False if event not found
        """
        event = self.get_security_event(event_id)
        if not event:
            return False
        
        event.resolve(resolution)
        self.last_updated = datetime.now()
        return True
    
    # Passenger Screening Management
    
    def create_passenger_screening(self, passenger_id: str, checkpoint_id: str, 
                                 lane_id: Optional[str] = None, 
                                 screening_type: ScreeningType = ScreeningType.STANDARD) -> PassengerScreening:
        """Create a new passenger screening record.
        
        Args:
            passenger_id: ID of the passenger being screened
            checkpoint_id: ID of the checkpoint where screening occurred
            lane_id: ID of the lane where screening occurred (optional)
            screening_type: Type of screening performed
            
        Returns:
            Newly created PassengerScreening object
        """
        screening = PassengerScreening(passenger_id=passenger_id, checkpoint_id=checkpoint_id, 
                                     lane_id=lane_id, screening_type=screening_type)
        self.passenger_screenings[screening.screening_id] = screening
        self.last_updated = datetime.now()
        return screening
    
    def get_passenger_screening(self, screening_id: str) -> Optional[PassengerScreening]:
        """Get a passenger screening record by ID.
        
        Args:
            screening_id: ID of the screening to retrieve
            
        Returns:
            PassengerScreening object if found, None otherwise
        """
        return self.passenger_screenings.get(screening_id)
    
    def get_passenger_screenings_by_passenger(self, passenger_id: str) -> List[PassengerScreening]:
        """Get all screening records for a specific passenger.
        
        Args:
            passenger_id: ID of the passenger to filter by
            
        Returns:
            List of PassengerScreening objects for the passenger
        """
        return [screening for screening in self.passenger_screenings.values() 
                if screening.passenger_id == passenger_id]
    
    def get_passenger_screenings_by_checkpoint(self, checkpoint_id: str) -> List[PassengerScreening]:
        """Get all passenger screenings at a specific checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint to filter by
            
        Returns:
            List of PassengerScreening objects at the checkpoint
        """
        return [screening for screening in self.passenger_screenings.values() 
                if screening.checkpoint_id == checkpoint_id]
    
    def get_passenger_screenings_by_result(self, result: ScreeningResult) -> List[PassengerScreening]:
        """Get all passenger screenings with a specific result.
        
        Args:
            result: Result to filter by
            
        Returns:
            List of PassengerScreening objects with the specified result
        """
        return [screening for screening in self.passenger_screenings.values() 
                if screening.result == result]
    
    def complete_passenger_screening(self, screening_id: str, result: ScreeningResult, 
                                   duration: float) -> bool:
        """Complete a passenger screening with results.
        
        Args:
            screening_id: ID of the screening to complete
            result: Result of the screening
            duration: Duration of the screening in seconds
            
        Returns:
            True if successful, False if screening not found
        """
        screening = self.get_passenger_screening(screening_id)
        if not screening:
            return False
        
        screening.complete_screening(result, duration)
        
        # Update system stats
        self.system_stats["passengers_processed_today"] += 1
        
        # If lane_id is provided, update lane stats
        if screening.lane_id:
            lane = self.get_lane(screening.lane_id)
            if lane:
                lane.record_passenger_processed(duration)
        
        self.last_updated = datetime.now()
        return True
    
    def record_prohibited_item(self, screening_id: str, item_type: str, 
                              description: str, action_taken: str) -> bool:
        """Record a prohibited item found during screening.
        
        Args:
            screening_id: ID of the screening where item was found
            item_type: Type of prohibited item
            description: Description of the item
            action_taken: Action taken regarding the item
            
        Returns:
            True if successful, False if screening not found
        """
        screening = self.get_passenger_screening(screening_id)
        if not screening:
            return False
        
        screening.add_prohibited_item(item_type, description, action_taken)
        
        # Update system stats
        self.system_stats["prohibited_items_found_today"] += 1
        
        # Create a security event for the prohibited item
        event = self.create_security_event(
            event_type=SecurityEventType.PROHIBITED_ITEM,
            checkpoint_id=screening.checkpoint_id,
            lane_id=screening.lane_id,
            severity="medium"  # Default severity for prohibited items
        )
        
        event.set_description(f"Prohibited item found: {item_type} - {description}")
        event.set_passenger(screening.passenger_id)
        
        # Link the security event to the screening
        screening.link_security_event(event.event_id)
        
        self.last_updated = datetime.now()
        return True
    
    # Baggage Screening Management
    
    def create_baggage_screening(self, baggage_id: str, checkpoint_id: str, 
                               passenger_id: Optional[str] = None, 
                               lane_id: Optional[str] = None) -> BaggageScreening:
        """Create a new baggage screening record.
        
        Args:
            baggage_id: ID of the baggage being screened
            checkpoint_id: ID of the checkpoint where screening occurred
            passenger_id: ID of the passenger who owns the baggage (optional)
            lane_id: ID of the lane where screening occurred (optional)
            
        Returns:
            Newly created BaggageScreening object
        """
        screening = BaggageScreening(baggage_id=baggage_id, checkpoint_id=checkpoint_id, 
                                   passenger_id=passenger_id, lane_id=lane_id)
        self.baggage_screenings[screening.screening_id] = screening
        self.last_updated = datetime.now()
        return screening
    
    def get_baggage_screening(self, screening_id: str) -> Optional[BaggageScreening]:
        """Get a baggage screening record by ID.
        
        Args:
            screening_id: ID of the screening to retrieve
            
        Returns:
            BaggageScreening object if found, None otherwise
        """
        return self.baggage_screenings.get(screening_id)
    
    def get_baggage_screenings_by_baggage(self, baggage_id: str) -> List[BaggageScreening]:
        """Get all screening records for a specific baggage item.
        
        Args:
            baggage_id: ID of the baggage to filter by
            
        Returns:
            List of BaggageScreening objects for the baggage
        """
        return [screening for screening in self.baggage_screenings.values() 
                if screening.baggage_id == baggage_id]
    
    def get_baggage_screenings_by_passenger(self, passenger_id: str) -> List[BaggageScreening]:
        """Get all baggage screenings for a specific passenger.
        
        Args:
            passenger_id: ID of the passenger to filter by
            
        Returns:
            List of BaggageScreening objects for the passenger
        """
        return [screening for screening in self.baggage_screenings.values() 
                if screening.passenger_id == passenger_id]
    
    def get_baggage_screenings_by_result(self, result: BaggageScreeningResult) -> List[BaggageScreening]:
        """Get all baggage screenings with a specific result.
        
        Args:
            result: Result to filter by
            
        Returns:
            List of BaggageScreening objects with the specified result
        """
        return [screening for screening in self.baggage_screenings.values() 
                if screening.result == result]
    
    def complete_baggage_screening(self, screening_id: str, result: BaggageScreeningResult, 
                                 duration: float) -> bool:
        """Complete a baggage screening with results.
        
        Args:
            screening_id: ID of the screening to complete
            result: Result of the screening
            duration: Duration of the screening in seconds
            
        Returns:
            True if successful, False if screening not found
        """
        screening = self.get_baggage_screening(screening_id)
        if not screening:
            return False
        
        screening.complete_screening(result, duration)
        
        # Update system stats
        self.system_stats["baggage_processed_today"] += 1
        
        # If equipment was used, update equipment stats
        for equipment_id in screening.equipment_ids:
            equipment = self.get_equipment(equipment_id)
            if equipment:
                equipment.record_item_processed()
                
                # If result indicates a prohibited item, record an alert
                if result in [BaggageScreeningResult.PROHIBITED_ITEM, BaggageScreeningResult.SUSPICIOUS]:
                    equipment.record_alert_triggered()
        
        self.last_updated = datetime.now()
        return True
    
    def record_baggage_prohibited_item(self, screening_id: str, item_type: str, 
                                     description: str, action_taken: str) -> bool:
        """Record a prohibited item found during baggage screening.
        
        Args:
            screening_id: ID of the screening where item was found
            item_type: Type of prohibited item
            description: Description of the item
            action_taken: Action taken regarding the item
            
        Returns:
            True if successful, False if screening not found
        """
        screening = self.get_baggage_screening(screening_id)
        if not screening:
            return False
        
        screening.add_prohibited_item(item_type, description, action_taken)
        
        # Update system stats
        self.system_stats["prohibited_items_found_today"] += 1
        
        # Create a security event for the prohibited item
        event = self.create_security_event(
            event_type=SecurityEventType.PROHIBITED_ITEM,
            checkpoint_id=screening.checkpoint_id,
            lane_id=screening.lane_id,
            severity="medium"  # Default severity for prohibited items
        )
        
        event.set_description(f"Prohibited item found in baggage: {item_type} - {description}")
        event.set_baggage(screening.baggage_id)
        
        if screening.passenger_id:
            event.set_passenger(screening.passenger_id)
        
        # Link the security event to the screening
        screening.link_security_event(event.event_id)
        
        self.last_updated = datetime.now()
        return True
    
    # Wait Time Management
    
    def record_wait_time(self, checkpoint_id: str, wait_time_minutes: float) -> bool:
        """Record a wait time sample for a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            wait_time_minutes: Wait time in minutes
            
        Returns:
            True if successful, False if checkpoint not found
        """
        checkpoint = self.get_checkpoint(checkpoint_id)
        if not checkpoint:
            return False
        
        # Update checkpoint wait time
        checkpoint.record_wait_time(wait_time_minutes)
        
        # Update system-wide wait time statistics
        self.system_stats["total_wait_time"] += wait_time_minutes
        self.system_stats["wait_time_samples"] += 1
        
        if self.system_stats["wait_time_samples"] > 0:
            self.system_stats["average_wait_time"] = (
                self.system_stats["total_wait_time"] / self.system_stats["wait_time_samples"]
            )
        
        self.last_updated = datetime.now()
        return True
    
    def get_average_wait_time(self, checkpoint_id: Optional[str] = None) -> float:
        """Get the average wait time for a checkpoint or system-wide.
        
        Args:
            checkpoint_id: ID of the checkpoint, or None for system-wide average
            
        Returns:
            Average wait time in minutes
        """
        if checkpoint_id:
            checkpoint = self.get_checkpoint(checkpoint_id)
            if checkpoint:
                return checkpoint.get_average_wait_time()
            return 0.0
        
        return self.system_stats["average_wait_time"]
    
    # Queue Management
    
    def update_queue_length(self, lane_id: str, queue_length: int) -> bool:
        """Update the queue length for a security lane.
        
        Args:
            lane_id: ID of the lane
            queue_length: Current number of passengers in queue
            
        Returns:
            True if successful, False if lane not found
        """
        lane = self.get_lane(lane_id)
        if not lane:
            return False
        
        lane.update_queue_length(queue_length)
        self.last_updated = datetime.now()
        return True
    
    def get_total_queue_length(self, checkpoint_id: str) -> int:
        """Get the total queue length across all lanes in a checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            Total queue length
        """
        lanes = self.get_lanes_by_checkpoint(checkpoint_id)
        return sum(lane.current_queue_length for lane in lanes)
    
    # System Statistics
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get current system statistics.
        
        Returns:
            Dictionary of system statistics
        """
        # Ensure counts are up to date
        self._update_open_lanes_count()
        self._update_officers_on_duty_count()
        
        return self.system_stats
    
    def get_checkpoint_stats(self, checkpoint_id: str) -> Dict[str, Any]:
        """Get statistics for a specific checkpoint.
        
        Args:
            checkpoint_id: ID of the checkpoint
            
        Returns:
            Dictionary of checkpoint statistics
        """
        checkpoint = self.get_checkpoint(checkpoint_id)
        if not checkpoint:
            return {}
        
        lanes = self.get_lanes_by_checkpoint(checkpoint_id)
        officers = self.get_officers_by_checkpoint(checkpoint_id)
        equipment_list = self.get_equipment_by_checkpoint(checkpoint_id)
        
        stats = {
            "checkpoint_id": checkpoint_id,
            "status": checkpoint.status.value,
            "open_lanes": len([lane for lane in lanes if lane.status == LaneStatus.OPEN]),
            "total_lanes": len(lanes),
            "officers_on_duty": len([officer for officer in officers if officer.status == OfficerStatus.ON_DUTY]),
            "total_officers": len(officers),
            "operational_equipment": len([equip for equip in equipment_list if equip.status == EquipmentStatus.OPERATIONAL]),
            "total_equipment": len(equipment_list),
            "current_queue_length": sum(lane.current_queue_length for lane in lanes),
            "average_wait_time": checkpoint.get_average_wait_time(),
            "passengers_processed_today": checkpoint.passengers_processed_today,
            "incidents_today": checkpoint.incidents_today
        }
        
        return stats
    
    def reset_daily_stats(self) -> None:
        """Reset daily statistics and save the current day's stats."""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # Save today's system stats
        self.daily_stats[today] = {
            "passengers_processed": self.system_stats["passengers_processed_today"],
            "baggage_processed": self.system_stats["baggage_processed_today"],
            "prohibited_items_found": self.system_stats["prohibited_items_found_today"],
            "average_wait_time": self.system_stats["average_wait_time"],
            "incidents": self.system_stats["incidents_today"],
            "open_lanes": self.system_stats["open_lanes"],
            "officers_on_duty": self.system_stats["officers_on_duty"]
        }
        
        # Reset system stats
        self.system_stats["passengers_processed_today"] = 0
        self.system_stats["baggage_processed_today"] = 0
        self.system_stats["prohibited_items_found_today"] = 0
        self.system_stats["total_wait_time"] = 0.0
        self.system_stats["wait_time_samples"] = 0
        self.system_stats["average_wait_time"] = 0.0
        self.system_stats["incidents_today"] = 0
        
        # Reset daily stats for all checkpoints and lanes
        for checkpoint in self.checkpoints.values():
            checkpoint.reset_daily_counters()
        
        for lane in self.lanes.values():
            lane.reset_daily_counters()
        
        self.last_updated = datetime.now()
    
    def get_daily_stats(self, date: str) -> Dict[str, Any]:
        """Get statistics for a specific date.
        
        Args:
            date: Date string in format 'YYYY-MM-DD'
            
        Returns:
            Dictionary of statistics for the date, or empty dict if not found
        """
        return self.daily_stats.get(date, {})
    
    # Helper methods
    
    def _update_open_lanes_count(self) -> None:
        """Update the count of open lanes in system stats."""
        self.system_stats["open_lanes"] = len(self.get_lanes_by_status(LaneStatus.OPEN))
    
    def _update_officers_on_duty_count(self) -> None:
        """Update the count of officers on duty in system stats."""
        self.system_stats["officers_on_duty"] = len(self.get_officers_by_status(OfficerStatus.ON_DUTY))
    
    # Data persistence
    
    def save_data(self) -> bool:
        """Save all security checkpoint data to JSON files.
        
        Returns:
            True if successful, False otherwise
        """
        if not self.data_dir:
            return False
        
        try:
            # Save checkpoints
            with open(os.path.join(self.data_dir, "checkpoints.json"), "w") as f:
                json.dump({
                    checkpoint_id: checkpoint.to_dict() 
                    for checkpoint_id, checkpoint in self.checkpoints.items()
                }, f, indent=2)
            
            # Save lanes
            with open(os.path.join(self.data_dir, "lanes.json"), "w") as f:
                json.dump({
                    lane_id: lane.to_dict() 
                    for lane_id, lane in self.lanes.items()
                }, f, indent=2)
            
            # Save officers
            with open(os.path.join(self.data_dir, "officers.json"), "w") as f:
                json.dump({
                    officer_id: officer.to_dict() 
                    for officer_id, officer in self.officers.items()
                }, f, indent=2)
            
            # Save equipment
            with open(os.path.join(self.data_dir, "equipment.json"), "w") as f:
                json.dump({
                    equipment_id: equipment.to_dict() 
                    for equipment_id, equipment in self.equipment.items()
                }, f, indent=2)
            
            # Save events
            with open(os.path.join(self.data_dir, "events.json"), "w") as f:
                json.dump({
                    event_id: event.to_dict() 
                    for event_id, event in self.events.items()
                }, f, indent=2)
            
            # Save passenger screenings
            with open(os.path.join(self.data_dir, "passenger_screenings.json"), "w") as f:
                json.dump({
                    screening_id: screening.to_dict() 
                    for screening_id, screening in self.passenger_screenings.items()
                }, f, indent=2)
            
            # Save baggage screenings
            with open(os.path.join(self.data_dir, "baggage_screenings.json"), "w") as f:
                json.dump({
                    screening_id: screening.to_dict() 
                    for screening_id, screening in self.baggage_screenings.items()
                }, f, indent=2)
            
            # Save system stats and daily stats
            with open(os.path.join(self.data_dir, "stats.json"), "w") as f:
                json.dump({
                    "system_stats": self.system_stats,
                    "daily_stats": self.daily_stats,
                    "last_updated": self.last_updated.isoformat()
                }, f, indent=2)
            
            return True
        except Exception as e:
            print(f"Error saving security checkpoint data: {e}")
            return False
    
    def load_data(self) -> bool:
        """Load all security checkpoint data from JSON files.
        
        Returns:
            True if successful, False otherwise
        """
        if not self.data_dir:
            return False
        
        try:
            # Load checkpoints
            checkpoint_path = os.path.join(self.data_dir, "checkpoints.json")
            if os.path.exists(checkpoint_path):
                with open(checkpoint_path, "r") as f:
                    checkpoint_data = json.load(f)
                    self.checkpoints = {
                        checkpoint_id: Checkpoint.from_dict(data)
                        for checkpoint_id, data in checkpoint_data.items()
                    }
            
            # Load lanes
            lanes_path = os.path.join(self.data_dir, "lanes.json")
            if os.path.exists(lanes_path):
                with open(lanes_path, "r") as f:
                    lane_data = json.load(f)
                    self.lanes = {
                        lane_id: SecurityLane.from_dict(data)
                        for lane_id, data in lane_data.items()
                    }
            
            # Load officers
            officers_path = os.path.join(self.data_dir, "officers.json")
            if os.path.exists(officers_path):
                with open(officers_path, "r") as f:
                    officer_data = json.load(f)
                    self.officers = {
                        officer_id: SecurityOfficer.from_dict(data)
                        for officer_id, data in officer_data.items()
                    }
            
            # Load equipment
            equipment_path = os.path.join(self.data_dir, "equipment.json")
            if os.path.exists(equipment_path):
                with open(equipment_path, "r") as f:
                    equipment_data = json.load(f)
                    self.equipment = {
                        equipment_id: SecurityEquipment.from_dict(data)
                        for equipment_id, data in equipment_data.items()
                    }
            
            # Load events
            events_path = os.path.join(self.data_dir, "events.json")
            if os.path.exists(events_path):
                with open(events_path, "r") as f:
                    event_data = json.load(f)
                    self.events = {
                        event_id: SecurityEvent.from_dict(data)
                        for event_id, data in event_data.items()
                    }
            
            # Load passenger screenings
            passenger_screenings_path = os.path.join(self.data_dir, "passenger_screenings.json")
            if os.path.exists(passenger_screenings_path):
                with open(passenger_screenings_path, "r") as f:
                    screening_data = json.load(f)
                    self.passenger_screenings = {
                        screening_id: PassengerScreening.from_dict(data)
                        for screening_id, data in screening_data.items()
                    }
            
            # Load baggage screenings
            baggage_screenings_path = os.path.join(self.data_dir, "baggage_screenings.json")
            if os.path.exists(baggage_screenings_path):
                with open(baggage_screenings_path, "r") as f:
                    screening_data = json.load(f)
                    self.baggage_screenings = {
                        screening_id: BaggageScreening.from_dict(data)
                        for screening_id, data in screening_data.items()
                    }
            
            # Load system stats and daily stats
            stats_path = os.path.join(self.data_dir, "stats.json")
            if os.path.exists(stats_path):
                with open(stats_path, "r") as f:
                    stats_data = json.load(f)
                    self.system_stats = stats_data.get("system_stats", self.system_stats)
                    self.daily_stats = stats_data.get("daily_stats", {})
                    
                    if "last_updated" in stats_data:
                        try:
                            self.last_updated = datetime.fromisoformat(stats_data["last_updated"])
                        except (ValueError, TypeError):
                            self.last_updated = datetime.now()
            
            return True
        except Exception as e:
            print(f"Error loading security checkpoint data: {e}")
            return False