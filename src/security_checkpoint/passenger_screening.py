#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Passenger Screening Module

This module handles the passenger screening process at security checkpoints.
"""

import enum
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any


class ScreeningType(enum.Enum):
    """Types of security screenings."""
    STANDARD = "standard"
    ENHANCED = "enhanced"
    EXPEDITED = "expedited"
    RANDOM = "random"


class ScreeningResult(enum.Enum):
    """Results of security screenings."""
    PENDING = "pending"
    PASS = "pass"
    SECONDARY = "secondary_screening_required"
    PROHIBITED_ITEM = "prohibited_item_found"
    FAIL = "fail"


class PassengerScreening:
    """Class representing a passenger screening event."""
    
    def __init__(self, passenger_id: str, checkpoint_id: str, screening_type: ScreeningType = ScreeningType.STANDARD):
        """Initialize a passenger screening.
        
        Args:
            passenger_id: ID of the passenger being screened
            checkpoint_id: ID of the checkpoint where screening occurs
            screening_type: Type of screening to perform
        """
        self.screening_id = str(uuid.uuid4())
        self.passenger_id = passenger_id
        self.checkpoint_id = checkpoint_id
        self.screening_type = screening_type
        self.start_time = datetime.now()
        self.end_time = None
        self.duration = None
        self.result = ScreeningResult.PENDING
        self.notes = ""
        self.officer_id = None
        self.lane_id = None
        self.equipment_used = []
        self.prohibited_items = []
        
    def complete(self, result: ScreeningResult, notes: str = "", prohibited_items: List[str] = None):
        """Complete the screening process.
        
        Args:
            result: Result of the screening
            notes: Additional notes about the screening
            prohibited_items: List of prohibited items found, if any
        """
        self.end_time = datetime.now()
        self.duration = (self.end_time - self.start_time).total_seconds()
        self.result = result
        self.notes = notes
        if prohibited_items:
            self.prohibited_items = prohibited_items
    
    def assign_officer(self, officer_id: str):
        """Assign a security officer to this screening.
        
        Args:
            officer_id: ID of the security officer
        """
        self.officer_id = officer_id
    
    def assign_lane(self, lane_id: str):
        """Assign a security lane to this screening.
        
        Args:
            lane_id: ID of the security lane
        """
        self.lane_id = lane_id
    
    def add_equipment(self, equipment_id: str):
        """Add equipment used in the screening.
        
        Args:
            equipment_id: ID of the equipment used
        """
        if equipment_id not in self.equipment_used:
            self.equipment_used.append(equipment_id)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the screening to a dictionary.
        
        Returns:
            Dictionary representation of the screening
        """
        return {
            "screening_id": self.screening_id,
            "passenger_id": self.passenger_id,
            "checkpoint_id": self.checkpoint_id,
            "screening_type": self.screening_type.value,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration": self.duration,
            "result": self.result.value,
            "notes": self.notes,
            "officer_id": self.officer_id,
            "lane_id": self.lane_id,
            "equipment_used": self.equipment_used,
            "prohibited_items": self.prohibited_items
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PassengerScreening':
        """Create a screening from a dictionary.
        
        Args:
            data: Dictionary representation of the screening
            
        Returns:
            PassengerScreening object
        """
        screening = cls(
            passenger_id=data["passenger_id"],
            checkpoint_id=data["checkpoint_id"],
            screening_type=ScreeningType(data["screening_type"])
        )
        screening.screening_id = data["screening_id"]
        screening.start_time = datetime.fromisoformat(data["start_time"]) if data["start_time"] else None
        screening.end_time = datetime.fromisoformat(data["end_time"]) if data["end_time"] else None
        screening.duration = data["duration"]
        screening.result = ScreeningResult(data["result"])
        screening.notes = data["notes"]
        screening.officer_id = data["officer_id"]
        screening.lane_id = data["lane_id"]
        screening.equipment_used = data["equipment_used"]
        screening.prohibited_items = data["prohibited_items"]
        return screening