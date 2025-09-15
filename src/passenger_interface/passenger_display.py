"""Passenger Display System for AI Smart Airport.

This module provides display interfaces for passengers to view flight information,
baggage status, and other relevant information.
"""

from typing import Dict, List, Optional, Any, Tuple
import logging
from datetime import datetime
from enum import Enum, auto

from ..architecture.presentation import UIConfig, UIType, AccessLevel, Dashboard, DashboardWidget


class DisplayType(Enum):
    """Types of passenger displays."""
    FLIGHT_INFO = auto()
    BAGGAGE_CLAIM = auto()
    GATE_INFO = auto()
    WAYFINDING = auto()
    GENERAL_INFO = auto()
    EMERGENCY = auto()


class PassengerDisplaySystem:
    """Passenger Display System for providing information to passengers."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the passenger display system.
        
        Args:
            config: Configuration for the display system
        """
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = config or {}
        self.displays: Dict[str, Dict[str, Any]] = {}
        self.content_cache: Dict[str, Dict[str, Any]] = {}
        self.logger.info("Passenger Display System initialized")
    
    def register_display(self, display_id: str, display_type: DisplayType, 
                        location: str, resolution: Tuple[int, int], 
                        orientation: str = "landscape") -> None:
        """Register a new display in the system.
        
        Args:
            display_id: Unique identifier for the display
            display_type: Type of display
            location: Physical location of the display
            resolution: Display resolution as (width, height)
            orientation: Display orientation (landscape or portrait)
        """
        self.displays[display_id] = {
            "display_id": display_id,
            "display_type": display_type,
            "location": location,
            "resolution": resolution,
            "orientation": orientation,
            "status": "active",
            "last_updated": datetime.now().isoformat(),
        }
        self.logger.info(f"Registered display {display_id} at {location}")
    
    def update_display_content(self, display_id: str, content: Dict[str, Any]) -> bool:
        """Update the content for a specific display.
        
        Args:
            display_id: Unique identifier for the display
            content: Content to display
            
        Returns:
            bool: True if successful, False otherwise
        """
        if display_id not in self.displays:
            self.logger.warning(f"Display {display_id} not found")
            return False
        
        self.content_cache[display_id] = {
            "content": content,
            "timestamp": datetime.now().isoformat(),
        }
        
        self.displays[display_id]["last_updated"] = datetime.now().isoformat()
        self.logger.debug(f"Updated content for display {display_id}")
        return True
    
    def get_display_content(self, display_id: str) -> Optional[Dict[str, Any]]:
        """Get the current content for a specific display.
        
        Args:
            display_id: Unique identifier for the display
            
        Returns:
            Optional[Dict[str, Any]]: Display content or None if not found
        """
        if display_id not in self.displays:
            self.logger.warning(f"Display {display_id} not found")
            return None
        
        return self.content_cache.get(display_id)
    
    def get_display_status(self, display_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of a specific display.
        
        Args:
            display_id: Unique identifier for the display
            
        Returns:
            Optional[Dict[str, Any]]: Display status or None if not found
        """
        if display_id not in self.displays:
            self.logger.warning(f"Display {display_id} not found")
            return None
        
        return self.displays.get(display_id)
    
    def update_flight_information(self, flight_data: List[Dict[str, Any]]) -> None:
        """Update flight information on relevant displays.
        
        Args:
            flight_data: List of flight information
        """
        # Find all flight info displays
        flight_displays = [d_id for d_id, d_info in self.displays.items() 
                          if d_info["display_type"] == DisplayType.FLIGHT_INFO]
        
        for display_id in flight_displays:
            self.update_display_content(display_id, {"flights": flight_data})
        
        self.logger.info(f"Updated flight information on {len(flight_displays)} displays")
    
    def update_baggage_information(self, baggage_data: List[Dict[str, Any]]) -> None:
        """Update baggage claim information on relevant displays.
        
        Args:
            baggage_data: List of baggage claim information
        """
        # Find all baggage claim displays
        baggage_displays = [d_id for d_id, d_info in self.displays.items() 
                           if d_info["display_type"] == DisplayType.BAGGAGE_CLAIM]
        
        for display_id in baggage_displays:
            self.update_display_content(display_id, {"baggage": baggage_data})
        
        self.logger.info(f"Updated baggage information on {len(baggage_displays)} displays")
    
    def display_emergency_message(self, message: str, severity: str = "high") -> None:
        """Display emergency message on all displays.
        
        Args:
            message: Emergency message to display
            severity: Severity level (low, medium, high)
        """
        emergency_content = {
            "type": "emergency",
            "message": message,
            "severity": severity,
            "timestamp": datetime.now().isoformat(),
        }
        
        # Update all displays with emergency message
        for display_id in self.displays:
            self.update_display_content(display_id, emergency_content)
        
        self.logger.warning(f"Emergency message displayed on all displays: {message}")
    
    def create_dashboard(self) -> Dashboard:
        """Create a dashboard for the passenger display system.
        
        Returns:
            Dashboard: Dashboard configuration
        """
        dashboard_id = "passenger_display_dashboard"
        dashboard = Dashboard(
            dashboard_id=dashboard_id,
            name="Passenger Display System Dashboard",
            description="Monitor and manage passenger displays",
            access_level=AccessLevel.OPERATOR,
            widgets=[
                DashboardWidget(
                    widget_id=f"{dashboard_id}_status",
                    widget_type="status",
                    title="Display Status",
                    data_source="passenger_display_status",
                    size={"width": 2, "height": 1},
                    position={"x": 0, "y": 0},
                ),
                DashboardWidget(
                    widget_id=f"{dashboard_id}_flight_info",
                    widget_type="table",
                    title="Flight Information",
                    data_source="flight_data",
                    size={"width": 2, "height": 2},
                    position={"x": 0, "y": 1},
                ),
                DashboardWidget(
                    widget_id=f"{dashboard_id}_baggage_info",
                    widget_type="table",
                    title="Baggage Information",
                    data_source="baggage_data",
                    size={"width": 2, "height": 2},
                    position={"x": 2, "y": 1},
                ),
            ],
        )
        
        return dashboard