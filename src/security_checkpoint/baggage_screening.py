#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Baggage Screening Module

This module handles the baggage screening process at security checkpoints.
"""

import enum
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any


class BaggageScreeningResult(enum.Enum):
    """Results of baggage screenings."""
    PENDING = "pending"
    CLEAR = "clear"
    MANUAL_INSPECTION = "manual_inspection_required"
    PROHIBITED_ITEM = "prohibited_item_found"
    SUSPICIOUS = "suspicious_content"


class BaggageScreening:
    """Class representing a baggage screening event."""
    
    def __init__(self, baggage_id: str, passenger_id: str, checkpoint_id: str):
        """Initialize a baggage screening.
        
        Args:
            baggage_id: ID of the baggage being screened
            passenger_id: ID of the passenger who owns the baggage
            checkpoint_id: ID of the checkpoint where screening occurs
        """
        self.screening_id = str(uuid.uuid4())
        self.baggage_id = baggage_id
        self.passenger_id = passenger_id
        self.checkpoint_id = checkpoint_id
        self.start_time = datetime.now()
        self.end_time = None
        self.duration = None
        self.result = BaggageScreeningResult.PENDING
        self.notes = ""
        self.officer_id = None
        self.equipment_id = None
        self.prohibited_items = []
        self.image_path = None
        
    def complete(self, result: BaggageScreeningResult, notes: str = "", prohibited_items: List[str] = None):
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
    
    def assign_equipment(self, equipment_id: str):
        """Assign equipment used in the screening.
        
        Args:
            equipment_id: ID of the equipment used
        """
        self.equipment_id = equipment_id
    
    def set_image_path(self, image_path: str):
        """Set the path to the screening image.
        
        Args:
            image_path: Path to the screening image
        """
        self.image_path = image_path
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the screening to a dictionary.
        
        Returns:
            Dictionary representation of the screening
        """
        return {
            "screening_id": self.screening_id,
            "baggage_id": self.baggage_id,
            "passenger_id": self.passenger_id,
            "checkpoint_id": self.checkpoint_id,
            "start_time": self.start_time.isoformat() if self.start_time else None,
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration": self.duration,
            "result": self.result.value,
            "notes": self.notes,
            "officer_id": self.officer_id,
            "equipment_id": self.equipment_id,
            "prohibited_items": self.prohibited_items,
            "image_path": self.image_path
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'BaggageScreening':
        """Create a screening from a dictionary.
        
        Args:
            data: Dictionary representation of the screening
            
        Returns:
            BaggageScreening object
        """
        screening = cls(
            baggage_id=data["baggage_id"],
            passenger_id=data["passenger_id"],
            checkpoint_id=data["checkpoint_id"]
        )
        screening.screening_id = data["screening_id"]
        screening.start_time = datetime.fromisoformat(data["start_time"]) if data["start_time"] else None
        screening.end_time = datetime.fromisoformat(data["end_time"]) if data["end_time"] else None
        screening.duration = data["duration"]
        screening.result = BaggageScreeningResult(data["result"])
        screening.notes = data["notes"]
        screening.officer_id = data["officer_id"]
        screening.equipment_id = data["equipment_id"]
        screening.prohibited_items = data["prohibited_items"]
        screening.image_path = data["image_path"]
        return screening