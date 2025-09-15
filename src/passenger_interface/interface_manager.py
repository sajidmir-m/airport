"""Passenger Interface Manager for AI Smart Airport.

This module provides a unified manager for all passenger interface components,
allowing for seamless integration and communication between different interfaces.
"""

from typing import Dict, List, Optional, Any, Callable
import logging
from datetime import datetime

from .passenger_display import PassengerDisplaySystem, DisplayType
from .mobile_app import PassengerMobileApp, AppFeature
from .kiosk import PassengerKiosk, KioskFunction
from .notification import PassengerNotificationSystem, NotificationType, NotificationPriority, NotificationChannel
from .events import EventBus, Event, EventType
from .config import PassengerInterfaceConfig
from .validation import DataValidator
from .exceptions import PassengerInterfaceError, ValidationError, ResourceNotFoundError


class PassengerInterfaceManager:
    """Manager for all passenger interface components.
    
    This class integrates all passenger interface components and provides
    a unified interface for managing passenger interactions across different
    interface types.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize the passenger interface manager.
        
        Args:
            config_path: Path to configuration file
        """
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
        # Initialize configuration
        self.config_manager = PassengerInterfaceConfig(config_path)
        self.config = self.config_manager.get()
        
        # Initialize validator
        self.validator = DataValidator()
        
        # Initialize event bus
        self.event_bus = EventBus()
        
        # Initialize all interface components
        self.display_system = PassengerDisplaySystem(self.config.get("display"))
        self.mobile_app = PassengerMobileApp(self.config.get("mobile_app"))
        self.kiosk = PassengerKiosk(self.config.get("kiosk"))
        self.notification_system = PassengerNotificationSystem(self.config.get("notification"))
        
        # Set up event handlers for cross-component communication
        self._setup_event_handlers()
        
        self.logger.info("Passenger Interface Manager initialized")
    
    def _setup_event_handlers(self) -> None:
        """Set up event handlers for cross-component communication."""
        # Subscribe to flight update events
        self.event_bus.subscribe(
            callback=self._handle_flight_update_event,
            event_types=[EventType.FLIGHT_UPDATE]
        )
        
        # Subscribe to gate change events
        self.event_bus.subscribe(
            callback=self._handle_gate_change_event,
            event_types=[EventType.GATE_CHANGE]
        )
        
        # Subscribe to baggage update events
        self.event_bus.subscribe(
            callback=self._handle_baggage_update_event,
            event_types=[EventType.BAGGAGE_UPDATE]
        )
        
        # Subscribe to boarding call events
        self.event_bus.subscribe(
            callback=self._handle_boarding_call_event,
            event_types=[EventType.BOARDING_CALL]
        )
        
        # Subscribe to emergency alert events
        self.event_bus.subscribe(
            callback=self._handle_emergency_alert_event,
            event_types=[EventType.EMERGENCY_ALERT]
        )
        
        self.logger.info("Event handlers set up for cross-component communication")
    
    def _handle_flight_update_event(self, event: Event) -> None:
        """Handle flight update events.
        
        Args:
            event: Flight update event
        """
        try:
            flight_data = event.data.get("flight_data")
            if flight_data:
                self.display_system.update_flight_information(flight_data)
                
                # Send notifications for relevant flight updates
                for flight in flight_data:
                    if "status_change" in flight and flight["status_change"]:
                        self.notification_system.send_flight_update(
                            flight_number=flight["flight_number"],
                            status=flight["status"],
                            departure_time=flight.get("departure_time"),
                            arrival_time=flight.get("arrival_time"),
                            gate=flight.get("gate")
                        )
        except Exception as e:
            self.logger.error(f"Error handling flight update event: {str(e)}")
    
    def _handle_gate_change_event(self, event: Event) -> None:
        """Handle gate change events.
        
        Args:
            event: Gate change event
        """
        try:
            flight_number = event.data.get("flight_number")
            new_gate = event.data.get("new_gate")
            departure_time = event.data.get("departure_time")
            
            if flight_number and new_gate:
                self.handle_gate_change(flight_number, new_gate, departure_time)
        except Exception as e:
            self.logger.error(f"Error handling gate change event: {str(e)}")
    
    def _handle_baggage_update_event(self, event: Event) -> None:
        """Handle baggage update events.
        
        Args:
            event: Baggage update event
        """
        try:
            baggage_data = event.data.get("baggage_data")
            if baggage_data:
                self.update_baggage_information(baggage_data)
        except Exception as e:
            self.logger.error(f"Error handling baggage update event: {str(e)}")
    
    def _handle_boarding_call_event(self, event: Event) -> None:
        """Handle boarding call events.
        
        Args:
            event: Boarding call event
        """
        try:
            flight_number = event.data.get("flight_number")
            gate = event.data.get("gate")
            boarding_status = event.data.get("boarding_status")
            priority_group = event.data.get("priority_group")
            
            if flight_number and gate and boarding_status:
                self.handle_boarding_call(flight_number, gate, boarding_status, priority_group)
        except Exception as e:
            self.logger.error(f"Error handling boarding call event: {str(e)}")
    
    def _handle_emergency_alert_event(self, event: Event) -> None:
        """Handle emergency alert events.
        
        Args:
            event: Emergency alert event
        """
        try:
            message = event.data.get("message")
            severity = event.data.get("severity", "high")
            
            if message:
                self.handle_emergency_situation(message, severity)
        except Exception as e:
            self.logger.error(f"Error handling emergency alert event: {str(e)}")
    
    def update_flight_information(self, flight_data: List[Dict[str, Any]]) -> bool:
        """Update flight information across all interfaces.
        
        Args:
            flight_data: List of flight information
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValidationError: If flight data is invalid
        """
        try:
            # Validate flight data
            for i, flight in enumerate(flight_data):
                try:
                    # Validate required fields
                    self.validator.validate_required(flight, ["flight_number"])
                    
                    # Validate flight number format
                    self.validator.validate_flight_number(flight["flight_number"])
                    
                    # Validate datetime fields if present
                    if "departure_time" in flight:
                        self.validator.validate_datetime(flight["departure_time"], "departure_time")
                    if "arrival_time" in flight:
                        self.validator.validate_datetime(flight["arrival_time"], "arrival_time")
                        
                except ValidationError as e:
                    raise ValidationError(f"Invalid flight data at index {i}: {str(e)}", f"flight_data[{i}]")
            
            # Publish event for flight update
            self.event_bus.publish(Event(
                event_type=EventType.FLIGHT_UPDATE,
                data={"flight_data": flight_data},
                source="interface_manager"
            ))
            
            # Direct update to display system
            self.display_system.update_flight_information(flight_data)
            
            # Send notifications for relevant flight updates
            for flight in flight_data:
                if "status_change" in flight and flight["status_change"]:
                    self.notification_system.send_flight_update(
                        flight_number=flight["flight_number"],
                        status=flight["status"],
                        departure_time=flight.get("departure_time"),
                        arrival_time=flight.get("arrival_time"),
                        gate=flight.get("gate")
                    )
            
            self.logger.info(f"Updated flight information across all interfaces for {len(flight_data)} flights")
            return True
            
        except ValidationError as e:
            self.logger.error(f"Validation error in update_flight_information: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating flight information: {str(e)}")
            return False
    
    def update_baggage_information(self, baggage_data: List[Dict[str, Any]]) -> bool:
        """Update baggage information across all interfaces.
        
        Args:
            baggage_data: List of baggage information
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValidationError: If baggage data is invalid
        """
        try:
            # Validate baggage data
            for i, baggage in enumerate(baggage_data):
                try:
                    # Validate required fields
                    self.validator.validate_required(baggage, ["bag_tag", "passenger_name", "status"])
                    
                    # Validate bag tag format
                    self.validator.validate_bag_tag(baggage["bag_tag"])
                    
                    # Validate string fields
                    self.validator.validate_string(baggage["passenger_name"], "passenger_name", min_length=2, max_length=100)
                    self.validator.validate_string(baggage["status"], "status", min_length=2, max_length=50)
                    
                    # Validate optional fields if present
                    if "location" in baggage:
                        self.validator.validate_string(baggage["location"], "location", max_length=100)
                    if "carousel" in baggage:
                        self.validator.validate_string(baggage["carousel"], "carousel", max_length=20)
                        
                except ValidationError as e:
                    raise ValidationError(f"Invalid baggage data at index {i}: {str(e)}", f"baggage_data[{i}]")
            
            # Publish event for baggage update
            self.event_bus.publish(Event(
                event_type=EventType.BAGGAGE_UPDATE,
                data={"baggage_data": baggage_data},
                source="interface_manager"
            ))
            
            # Update displays
            self.display_system.update_baggage_information(baggage_data)
            
            # Send notifications for baggage updates
            for baggage in baggage_data:
                if "status_change" in baggage and baggage["status_change"]:
                    self.notification_system.send_baggage_update(
                        passenger_name=baggage["passenger_name"],
                        bag_tag=baggage["bag_tag"],
                        status=baggage["status"],
                        location=baggage.get("location"),
                        carousel=baggage.get("carousel")
                    )
            
            self.logger.info(f"Updated baggage information across all interfaces for {len(baggage_data)} items")
            return True
            
        except ValidationError as e:
            self.logger.error(f"Validation error in update_baggage_information: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error updating baggage information: {str(e)}")
            return False
    
    def handle_gate_change(self, flight_number: str, new_gate: str, 
                          departure_time: Optional[str] = None) -> bool:
        """Handle gate change across all interfaces.
        
        Args:
            flight_number: Flight number
            new_gate: New gate assignment
            departure_time: Optional departure time
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValidationError: If input data is invalid
        """
        try:
            # Validate inputs
            self.validator.validate_flight_number(flight_number)
            self.validator.validate_string(new_gate, "new_gate", min_length=1, max_length=10)
            
            if departure_time:
                self.validator.validate_datetime(departure_time, "departure_time")
            
            # Create flight update data
            flight_data = [{
                "flight_number": flight_number,
                "gate": new_gate,
                "departure_time": departure_time,
                "status_change": True,
                "status": "Gate Changed"
            }]
            
            # Publish event for gate change
            self.event_bus.publish(Event(
                event_type=EventType.GATE_CHANGE,
                data={
                    "flight_number": flight_number,
                    "new_gate": new_gate,
                    "departure_time": departure_time
                },
                source="interface_manager"
            ))
            
            # Update displays with gate change
            self.display_system.update_flight_information(flight_data)
            
            # Send gate change notifications
            self.notification_system.send_gate_change(
                flight_number=flight_number,
                new_gate=new_gate,
                departure_time=departure_time
            )
            
            self.logger.info(f"Handled gate change for flight {flight_number} to gate {new_gate}")
            return True
            
        except ValidationError as e:
            self.logger.error(f"Validation error in handle_gate_change: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error handling gate change: {str(e)}")
            return False
    
    def handle_boarding_call(self, flight_number: str, gate: str, 
                           boarding_status: str, priority_group: Optional[str] = None) -> bool:
        """Handle boarding call across all interfaces.
        
        Args:
            flight_number: Flight number
            gate: Gate number
            boarding_status: Current boarding status (e.g., "Now Boarding", "Final Call")
            priority_group: Optional priority group being called
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValidationError: If input data is invalid
        """
        try:
            # Validate inputs
            self.validator.validate_flight_number(flight_number)
            self.validator.validate_string(gate, "gate", min_length=1, max_length=10)
            self.validator.validate_string(boarding_status, "boarding_status", min_length=2, max_length=50)
            
            if priority_group:
                self.validator.validate_string(priority_group, "priority_group", max_length=20)
            
            # Create flight update data
            flight_data = [{
                "flight_number": flight_number,
                "gate": gate,
                "status_change": True,
                "status": boarding_status
            }]
            
            # Publish event for boarding call
            self.event_bus.publish(Event(
                event_type=EventType.BOARDING_CALL,
                data={
                    "flight_number": flight_number,
                    "gate": gate,
                    "boarding_status": boarding_status,
                    "priority_group": priority_group
                },
                source="interface_manager"
            ))
            
            # Update displays with boarding information
            self.display_system.update_flight_information(flight_data)
            
            # Send boarding notifications
            self.notification_system.send_boarding_call(
                flight_number=flight_number,
                gate=gate,
                boarding_status=boarding_status,
                priority_group=priority_group
            )
            
            self.logger.info(f"Handled boarding call for flight {flight_number} at gate {gate}")
            return True
            
        except ValidationError as e:
            self.logger.error(f"Validation error in handle_boarding_call: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error handling boarding call: {str(e)}")
            return False
    
    def handle_emergency_situation(self, message: str, severity: str = "high") -> bool:
        """Handle emergency situation across all interfaces.
        
        Args:
            message: Emergency message
            severity: Severity level (default: high)
            
        Returns:
            bool: True if successful, False otherwise
            
        Raises:
            ValidationError: If input data is invalid
        """
        try:
            # Validate inputs
            self.validator.validate_string(message, "message", min_length=5, max_length=500)
            self.validator.validate_string(severity, "severity", min_length=2, max_length=20)
            
            # Normalize severity to lowercase for comparison
            severity = severity.lower()
            
            # Validate severity is one of the allowed values
            if severity not in ["low", "medium", "high", "critical"]:
                raise ValidationError("Severity must be one of: low, medium, high, critical", "severity")
            
            # Publish event for emergency alert
            self.event_bus.publish(Event(
                event_type=EventType.EMERGENCY_ALERT,
                data={
                    "message": message,
                    "severity": severity
                },
                source="interface_manager"
            ))
            
            # Display emergency message on all displays
            self.display_system.display_emergency_message(message, severity)
            
            # Send emergency notifications
            notification_priority = NotificationPriority.URGENT
            self.notification_system.create_notification(
                notification_type=NotificationType.SECURITY_ALERT,
                subject="EMERGENCY ALERT",
                message=message,
                priority=notification_priority,
                channels=[NotificationChannel.MOBILE_PUSH, NotificationChannel.SMS, 
                         NotificationChannel.DISPLAY_BOARD, NotificationChannel.ANNOUNCEMENT]
            )
            
            self.logger.warning(f"Handled emergency situation with severity {severity}: {message}")
            return True
            
        except ValidationError as e:
            self.logger.error(f"Validation error in handle_emergency_situation: {str(e)}")
            raise
        except Exception as e:
            self.logger.error(f"Error handling emergency situation: {str(e)}")
            return False
    
    def get_interface_status(self) -> Dict[str, Any]:
        """Get status of all passenger interface components.
        
        Returns:
            Dict containing status information for all components
            
        Raises:
            Exception: If there's an error retrieving status information
        """
        try:
            # Get display system status
            display_status = {
                "total_displays": len(self.display_system.displays),
                "active_displays": sum(1 for d in self.display_system.displays.values() if d.get("status") == "active"),
                "display_types": {}
            }
            
            # Count displays by type
            for display in self.display_system.displays.values():
                display_type = display.get("type", "unknown")
                if display_type not in display_status["display_types"]:
                    display_status["display_types"][display_type] = 0
                display_status["display_types"][display_type] += 1
            
            # Get mobile app status
            mobile_status = {
                "users_count": len(self.mobile_app.users),
                "active_sessions": sum(1 for s in self.mobile_app.sessions.values() if s.get("active", False)),
                "available_features": [feature.value for feature in AppFeature]
            }
            
            # Get kiosk status
            kiosk_status = {
                "kiosks_count": len(self.kiosk.kiosks),
                "active_kiosks": sum(1 for k in self.kiosk.kiosks.values() if k.get("status") == "active"),
                "active_sessions": sum(1 for s in self.kiosk.sessions.values() if s.get("active", False)),
                "kiosks_by_terminal": {}
            }
            
            # Count kiosks by terminal
            for kiosk in self.kiosk.kiosks.values():
                terminal = kiosk.get("terminal", "unknown")
                if terminal not in kiosk_status["kiosks_by_terminal"]:
                    kiosk_status["kiosks_by_terminal"][terminal] = 0
                kiosk_status["kiosks_by_terminal"][terminal] += 1
            
            # Get notification system status
            notification_status = {
                "subscribers_count": len(self.notification_system.subscribers),
                "notifications_sent": len(self.notification_system.notifications),
                "notifications_by_type": {},
                "notifications_by_channel": {}
            }
            
            # Count notifications by type and channel
            for notification in self.notification_system.notifications:
                n_type = notification.get("type", "unknown").value
                if n_type not in notification_status["notifications_by_type"]:
                    notification_status["notifications_by_type"][n_type] = 0
                notification_status["notifications_by_type"][n_type] += 1
                
                for channel in notification.get("channels", []):
                    channel_name = channel.value
                    if channel_name not in notification_status["notifications_by_channel"]:
                        notification_status["notifications_by_channel"][channel_name] = 0
                    notification_status["notifications_by_channel"][channel_name] += 1
            
            # Get event bus status
            event_status = {
                "total_subscribers": len(self.event_bus.subscribers),
                "events_by_type": {}
            }
            
            # Compile complete status
            status = {
                "timestamp": datetime.now().isoformat(),
                "display_system": display_status,
                "mobile_app": mobile_status,
                "kiosk": kiosk_status,
                "notification_system": notification_status,
                "event_system": event_status
            }
            
            return status
            
        except Exception as e:
            self.logger.error(f"Error retrieving interface status: {str(e)}")
            raise