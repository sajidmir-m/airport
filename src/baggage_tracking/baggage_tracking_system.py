#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Baggage Tracking System

This module provides the main interface for tracking baggage throughout the airport.
"""

from typing import Dict, List, Optional, Any
import uuid
from datetime import datetime

class BaggageTrackingSystem:
    """Main class for tracking baggage throughout the airport."""
    
    def __init__(self):
        """Initialize the baggage tracking system."""
        self.baggage = {}
        self.tracking_events = []
        self.carousels = {}
        self.scanners = {}
        self.sorters = {}
        
    def register_baggage(self, passenger_id: str, flight_id: str, weight: float) -> str:
        """Register a new piece of baggage in the system.
        
        Args:
            passenger_id: ID of the passenger who owns the baggage
            flight_id: ID of the flight the baggage is for
            weight: Weight of the baggage in kg
            
        Returns:
            Baggage ID
        """
        baggage_id = str(uuid.uuid4())
        self.baggage[baggage_id] = {
            "baggage_id": baggage_id,
            "passenger_id": passenger_id,
            "flight_id": flight_id,
            "weight": weight,
            "status": "checked_in",
            "location": "check_in",
            "timestamp": datetime.now(),
            "tags": []
        }
        
        self._add_tracking_event(baggage_id, "check_in", "Baggage checked in")
        return baggage_id
    
    def update_baggage_location(self, baggage_id: str, location: str, status: str = None) -> bool:
        """Update the location of a piece of baggage.
        
        Args:
            baggage_id: ID of the baggage
            location: New location of the baggage
            status: New status of the baggage (optional)
            
        Returns:
            True if successful, False otherwise
        """
        if baggage_id not in self.baggage:
            return False
            
        self.baggage[baggage_id]["location"] = location
        if status:
            self.baggage[baggage_id]["status"] = status
        self.baggage[baggage_id]["timestamp"] = datetime.now()
        
        self._add_tracking_event(baggage_id, location, f"Baggage moved to {location}")
        return True
    
    def get_baggage_info(self, baggage_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a piece of baggage.
        
        Args:
            baggage_id: ID of the baggage
            
        Returns:
            Baggage information or None if not found
        """
        return self.baggage.get(baggage_id)
    
    def get_passenger_baggage(self, passenger_id: str) -> List[Dict[str, Any]]:
        """Get all baggage for a passenger.
        
        Args:
            passenger_id: ID of the passenger
            
        Returns:
            List of baggage information
        """
        return [bag for bag in self.baggage.values() if bag["passenger_id"] == passenger_id]
    
    def get_flight_baggage(self, flight_id: str) -> List[Dict[str, Any]]:
        """Get all baggage for a flight.
        
        Args:
            flight_id: ID of the flight
            
        Returns:
            List of baggage information
        """
        return [bag for bag in self.baggage.values() if bag["flight_id"] == flight_id]
    
    def _add_tracking_event(self, baggage_id: str, location: str, description: str) -> None:
        """Add a tracking event for a piece of baggage.
        
        Args:
            baggage_id: ID of the baggage
            location: Location where the event occurred
            description: Description of the event
        """
        self.tracking_events.append({
            "event_id": str(uuid.uuid4()),
            "baggage_id": baggage_id,
            "location": location,
            "description": description,
            "timestamp": datetime.now()
        })
    
    def get_tracking_history(self, baggage_id: str) -> List[Dict[str, Any]]:
        """Get the tracking history for a piece of baggage.
        
        Args:
            baggage_id: ID of the baggage
            
        Returns:
            List of tracking events
        """
        return [event for event in self.tracking_events if event["baggage_id"] == baggage_id]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get the status of the baggage tracking system.
        
        Returns:
            System status information
        """
        total_baggage = len(self.baggage)
        baggage_by_status = {}
        for bag in self.baggage.values():
            status = bag["status"]
            if status not in baggage_by_status:
                baggage_by_status[status] = 0
            baggage_by_status[status] += 1
        
        return {
            "total_baggage": total_baggage,
            "baggage_by_status": baggage_by_status,
            "total_events": len(self.tracking_events),
            "carousels": len(self.carousels),
            "scanners": len(self.scanners),
            "sorters": len(self.sorters)
        }