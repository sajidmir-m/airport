"""Passenger Kiosk Interface for AI Smart Airport.

This module provides self-service kiosk interfaces for passengers to check-in,
print boarding passes, and perform other self-service operations.
"""

from typing import Dict, List, Optional, Any
import logging
from datetime import datetime
from enum import Enum, auto
import uuid

from ..architecture.presentation import UIConfig, UIType, AccessLevel


class KioskFunction(Enum):
    """Functions available in passenger kiosks."""
    CHECK_IN = auto()
    BOARDING_PASS = auto()
    BAG_TAG = auto()
    FLIGHT_INFO = auto()
    WAYFINDING = auto()
    CUSTOMER_SERVICE = auto()


class PassengerKiosk:
    """Self-service kiosk interface for passengers."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the passenger kiosk interface.
        
        Args:
            config: Configuration for the kiosk
        """
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = config or {}
        self.kiosks: Dict[str, Dict[str, Any]] = {}
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.functions: Dict[KioskFunction, bool] = {func: True for func in KioskFunction}
        self.logger.info("Passenger Kiosk interface initialized")
    
    def register_kiosk(self, kiosk_id: str, location: str, terminal: str) -> bool:
        """Register a new kiosk in the system.
        
        Args:
            kiosk_id: Unique identifier for the kiosk
            location: Physical location of the kiosk
            terminal: Terminal where the kiosk is located
            
        Returns:
            bool: True if successful, False otherwise
        """
        if kiosk_id in self.kiosks:
            self.logger.warning(f"Kiosk {kiosk_id} already registered")
            return False
        
        self.kiosks[kiosk_id] = {
            "kiosk_id": kiosk_id,
            "location": location,
            "terminal": terminal,
            "status": "active",
            "last_maintenance": datetime.now().isoformat(),
            "registered_at": datetime.now().isoformat(),
        }
        self.logger.info(f"Registered kiosk {kiosk_id} at {location} in {terminal}")
        return True
    
    def start_session(self, kiosk_id: str) -> Optional[str]:
        """Start a new session on a kiosk.
        
        Args:
            kiosk_id: Unique identifier for the kiosk
            
        Returns:
            Optional[str]: Session ID if successful, None otherwise
        """
        if kiosk_id not in self.kiosks:
            self.logger.warning(f"Kiosk {kiosk_id} not found")
            return None
        
        if self.kiosks[kiosk_id]["status"] != "active":
            self.logger.warning(f"Kiosk {kiosk_id} is not active")
            return None
        
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            "session_id": session_id,
            "kiosk_id": kiosk_id,
            "started_at": datetime.now().isoformat(),
            "last_activity": datetime.now().isoformat(),
            "active": True,
            "passenger_data": {},
        }
        
        self.logger.info(f"Started session {session_id} on kiosk {kiosk_id}")
        return session_id
    
    def end_session(self, session_id: str) -> bool:
        """End a kiosk session.
        
        Args:
            session_id: Unique identifier for the session
            
        Returns:
            bool: True if successful, False otherwise
        """
        if session_id not in self.sessions:
            self.logger.warning(f"Session {session_id} not found")
            return False
        
        self.sessions[session_id]["active"] = False
        self.sessions[session_id]["ended_at"] = datetime.now().isoformat()
        self.logger.info(f"Ended session {session_id}")
        return True
    
    def check_in_passenger(self, session_id: str, pnr: str, last_name: str) -> Dict[str, Any]:
        """Check in a passenger using PNR and last name.
        
        Args:
            session_id: Unique identifier for the session
            pnr: Passenger Name Record
            last_name: Passenger's last name
            
        Returns:
            Dict[str, Any]: Check-in result or error
        """
        if session_id not in self.sessions or not self.sessions[session_id]["active"]:
            return {"error": "Invalid or inactive session"}
        
        if not self.functions[KioskFunction.CHECK_IN]:
            return {"error": "Check-in function is currently unavailable"}
        
        # Update session activity
        self.sessions[session_id]["last_activity"] = datetime.now().isoformat()
        
        # In a real implementation, this would query a reservation system
        # For now, return mock data
        passenger_data = {
            "pnr": pnr,
            "last_name": last_name,
            "first_name": "John",
            "flight_number": "AI123",
            "departure": "Delhi (DEL)",
            "arrival": "Mumbai (BOM)",
            "date": "2023-06-15",
            "departure_time": "10:30:00",
            "checked_in": True,
            "seat": "12A",
        }
        
        # Store passenger data in session
        self.sessions[session_id]["passenger_data"] = passenger_data
        
        return {
            "success": True,
            "message": "Check-in successful",
            "passenger": passenger_data,
        }
    
    def print_boarding_pass(self, session_id: str) -> Dict[str, Any]:
        """Print boarding pass for checked-in passenger.
        
        Args:
            session_id: Unique identifier for the session
            
        Returns:
            Dict[str, Any]: Boarding pass information or error
        """
        if session_id not in self.sessions or not self.sessions[session_id]["active"]:
            return {"error": "Invalid or inactive session"}
        
        if not self.functions[KioskFunction.BOARDING_PASS]:
            return {"error": "Boarding pass function is currently unavailable"}
        
        # Check if passenger is checked in
        passenger_data = self.sessions[session_id].get("passenger_data", {})
        if not passenger_data or not passenger_data.get("checked_in"):
            return {"error": "Passenger not checked in"}
        
        # Update session activity
        self.sessions[session_id]["last_activity"] = datetime.now().isoformat()
        
        # In a real implementation, this would send a print command to the kiosk printer
        # For now, just log it
        kiosk_id = self.sessions[session_id]["kiosk_id"]
        self.logger.info(f"Printing boarding pass on kiosk {kiosk_id} for {passenger_data['first_name']} {passenger_data['last_name']}")
        
        return {
            "success": True,
            "message": "Boarding pass printed successfully",
            "boarding_pass": {
                "pnr": passenger_data["pnr"],
                "passenger_name": f"{passenger_data['first_name']} {passenger_data['last_name']}",
                "flight": passenger_data["flight_number"],
                "departure": passenger_data["departure"],
                "arrival": passenger_data["arrival"],
                "date": passenger_data["date"],
                "departure_time": passenger_data["departure_time"],
                "seat": passenger_data["seat"],
                "gate": "B12",  # This would come from flight data in a real implementation
                "boarding_time": "10:00:00",  # This would come from flight data in a real implementation
            }
        }
    
    def print_bag_tag(self, session_id: str, num_bags: int) -> Dict[str, Any]:
        """Print baggage tags for checked-in passenger.
        
        Args:
            session_id: Unique identifier for the session
            num_bags: Number of bags to check in
            
        Returns:
            Dict[str, Any]: Bag tag information or error
        """
        if session_id not in self.sessions or not self.sessions[session_id]["active"]:
            return {"error": "Invalid or inactive session"}
        
        if not self.functions[KioskFunction.BAG_TAG]:
            return {"error": "Bag tag function is currently unavailable"}
        
        # Check if passenger is checked in
        passenger_data = self.sessions[session_id].get("passenger_data", {})
        if not passenger_data or not passenger_data.get("checked_in"):
            return {"error": "Passenger not checked in"}
        
        if num_bags <= 0 or num_bags > 10:  # Arbitrary limit
            return {"error": "Invalid number of bags"}
        
        # Update session activity
        self.sessions[session_id]["last_activity"] = datetime.now().isoformat()
        
        # In a real implementation, this would send a print command to the kiosk printer
        # and register the bags in the baggage handling system
        # For now, just log it
        kiosk_id = self.sessions[session_id]["kiosk_id"]
        self.logger.info(f"Printing {num_bags} bag tags on kiosk {kiosk_id} for {passenger_data['first_name']} {passenger_data['last_name']}")
        
        # Generate bag tags
        bag_tags = []
        for i in range(num_bags):
            tag_id = f"{passenger_data['flight_number']}-{passenger_data['pnr']}-{i+1}"
            bag_tags.append({
                "tag_id": tag_id,
                "passenger_name": f"{passenger_data['first_name']} {passenger_data['last_name']}",
                "flight": passenger_data["flight_number"],
                "departure": passenger_data["departure"],
                "arrival": passenger_data["arrival"],
                "date": passenger_data["date"],
            })
        
        return {
            "success": True,
            "message": f"{num_bags} bag tags printed successfully",
            "bag_tags": bag_tags,
        }
    
    def get_flight_info(self, session_id: str, flight_number: str) -> Dict[str, Any]:
        """Get flight information.
        
        Args:
            session_id: Unique identifier for the session
            flight_number: Flight number to get information for
            
        Returns:
            Dict[str, Any]: Flight information or error
        """
        if session_id not in self.sessions or not self.sessions[session_id]["active"]:
            return {"error": "Invalid or inactive session"}
        
        if not self.functions[KioskFunction.FLIGHT_INFO]:
            return {"error": "Flight information function is currently unavailable"}
        
        # Update session activity
        self.sessions[session_id]["last_activity"] = datetime.now().isoformat()
        
        # In a real implementation, this would query a flight information system
        # For now, return mock data
        return {
            "success": True,
            "flight": {
                "flight_number": flight_number,
                "airline": "Air India",
                "departure": "Delhi (DEL)",
                "arrival": "Mumbai (BOM)",
                "scheduled_departure": "2023-06-15T10:30:00",
                "estimated_departure": "2023-06-15T10:45:00",
                "status": "On Time",
                "gate": "B12",
                "terminal": "T3",
            }
        }
    
    def request_customer_service(self, session_id: str, issue_type: str, description: str) -> Dict[str, Any]:
        """Request customer service assistance.
        
        Args:
            session_id: Unique identifier for the session
            issue_type: Type of issue (e.g., "check-in", "baggage", "technical")
            description: Description of the issue
            
        Returns:
            Dict[str, Any]: Service request confirmation or error
        """
        if session_id not in self.sessions or not self.sessions[session_id]["active"]:
            return {"error": "Invalid or inactive session"}
        
        if not self.functions[KioskFunction.CUSTOMER_SERVICE]:
            return {"error": "Customer service function is currently unavailable"}
        
        # Update session activity
        self.sessions[session_id]["last_activity"] = datetime.now().isoformat()
        
        # Get kiosk information
        kiosk_id = self.sessions[session_id]["kiosk_id"]
        kiosk_info = self.kiosks[kiosk_id]
        
        # In a real implementation, this would create a service request in a customer service system
        # For now, just log it
        request_id = str(uuid.uuid4())
        self.logger.info(f"Customer service request {request_id} from kiosk {kiosk_id}: {issue_type} - {description}")
        
        return {
            "success": True,
            "message": "Customer service request submitted successfully",
            "request_id": request_id,
            "estimated_wait_time": "5-10 minutes",
        }
    
    def update_kiosk_status(self, kiosk_id: str, status: str) -> bool:
        """Update the status of a kiosk.
        
        Args:
            kiosk_id: Unique identifier for the kiosk
            status: New status ("active", "maintenance", "offline")
            
        Returns:
            bool: True if successful, False otherwise
        """
        if kiosk_id not in self.kiosks:
            self.logger.warning(f"Kiosk {kiosk_id} not found")
            return False
        
        old_status = self.kiosks[kiosk_id]["status"]
        self.kiosks[kiosk_id]["status"] = status
        self.logger.info(f"Updated kiosk {kiosk_id} status from {old_status} to {status}")
        
        # If kiosk is going offline, end all active sessions on this kiosk
        if status != "active":
            for session_id, session in self.sessions.items():
                if session.get("kiosk_id") == kiosk_id and session.get("active", False):
                    self.end_session(session_id)
        
        return True
    
    def toggle_function(self, function: KioskFunction, enabled: bool) -> None:
        """Enable or disable a specific kiosk function.
        
        Args:
            function: The function to toggle
            enabled: Whether the function should be enabled
        """
        self.functions[function] = enabled
        self.logger.info(f"Function {function.name} {'enabled' if enabled else 'disabled'}")
    
    def get_kiosk_stats(self) -> Dict[str, Any]:
        """Get statistics about kiosk usage.
        
        Returns:
            Dict[str, Any]: Usage statistics
        """
        active_kiosks = sum(1 for k in self.kiosks.values() if k.get("status") == "active")
        active_sessions = sum(1 for s in self.sessions.values() if s.get("active", False))
        
        return {
            "total_kiosks": len(self.kiosks),
            "active_kiosks": active_kiosks,
            "active_sessions": active_sessions,
            "functions_status": {f.name: self.functions[f] for f in self.functions},
        }