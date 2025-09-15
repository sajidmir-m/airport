"""Passenger Notification System for AI Smart Airport.

This module provides notification services for passengers, including flight updates,
baggage status changes, and other important information.
"""

from typing import Dict, List, Optional, Any, Callable
import logging
from datetime import datetime
from enum import Enum, auto
import uuid


class NotificationType(Enum):
    """Types of passenger notifications."""
    FLIGHT_UPDATE = auto()
    GATE_CHANGE = auto()
    BAGGAGE_STATUS = auto()
    BOARDING_CALL = auto()
    SECURITY_ALERT = auto()
    GENERAL_INFO = auto()
    PROMOTIONAL = auto()


class NotificationPriority(Enum):
    """Priority levels for notifications."""
    LOW = auto()
    MEDIUM = auto()
    HIGH = auto()
    URGENT = auto()


class NotificationChannel(Enum):
    """Channels for delivering notifications."""
    MOBILE_PUSH = auto()
    SMS = auto()
    EMAIL = auto()
    DISPLAY_BOARD = auto()
    KIOSK = auto()
    ANNOUNCEMENT = auto()


class PassengerNotificationSystem:
    """Notification system for passengers."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize the passenger notification system.
        
        Args:
            config: Configuration for the notification system
        """
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = config or {}
        self.notifications: Dict[str, Dict[str, Any]] = {}
        self.subscribers: Dict[str, Dict[str, Any]] = {}
        self.channel_handlers: Dict[NotificationChannel, Callable[[Dict[str, Any]], bool]] = {}
        self.logger.info("Passenger Notification System initialized")
    
    def register_subscriber(self, passenger_id: str, channels: Dict[NotificationChannel, str]) -> bool:
        """Register a passenger to receive notifications.
        
        Args:
            passenger_id: Unique identifier for the passenger
            channels: Dictionary mapping notification channels to contact information
                      (e.g., {NotificationChannel.EMAIL: "passenger@example.com"})
            
        Returns:
            bool: True if successful, False otherwise
        """
        if passenger_id in self.subscribers:
            self.logger.warning(f"Passenger {passenger_id} already registered")
            return False
        
        self.subscribers[passenger_id] = {
            "passenger_id": passenger_id,
            "channels": channels,
            "preferences": {
                NotificationType.FLIGHT_UPDATE: True,
                NotificationType.GATE_CHANGE: True,
                NotificationType.BAGGAGE_STATUS: True,
                NotificationType.BOARDING_CALL: True,
                NotificationType.SECURITY_ALERT: True,
                NotificationType.GENERAL_INFO: True,
                NotificationType.PROMOTIONAL: False,  # Opt-out by default
            },
            "registered_at": datetime.now().isoformat(),
        }
        self.logger.info(f"Registered passenger {passenger_id} for notifications")
        return True
    
    def unregister_subscriber(self, passenger_id: str) -> bool:
        """Unregister a passenger from notifications.
        
        Args:
            passenger_id: Unique identifier for the passenger
            
        Returns:
            bool: True if successful, False otherwise
        """
        if passenger_id not in self.subscribers:
            self.logger.warning(f"Passenger {passenger_id} not registered")
            return False
        
        del self.subscribers[passenger_id]
        self.logger.info(f"Unregistered passenger {passenger_id} from notifications")
        return True
    
    def update_preferences(self, passenger_id: str, preferences: Dict[NotificationType, bool]) -> bool:
        """Update notification preferences for a passenger.
        
        Args:
            passenger_id: Unique identifier for the passenger
            preferences: Dictionary mapping notification types to boolean preferences
            
        Returns:
            bool: True if successful, False otherwise
        """
        if passenger_id not in self.subscribers:
            self.logger.warning(f"Passenger {passenger_id} not registered")
            return False
        
        # Update only the provided preferences
        for notification_type, enabled in preferences.items():
            self.subscribers[passenger_id]["preferences"][notification_type] = enabled
        
        self.logger.info(f"Updated preferences for passenger {passenger_id}")
        return True
    
    def register_channel_handler(self, channel: NotificationChannel, 
                                handler: Callable[[Dict[str, Any]], bool]) -> None:
        """Register a handler for a notification channel.
        
        Args:
            channel: The notification channel
            handler: Function that handles sending notifications through the channel
        """
        self.channel_handlers[channel] = handler
        self.logger.info(f"Registered handler for {channel.name} channel")
    
    def create_notification(self, notification_type: NotificationType, 
                           priority: NotificationPriority, 
                           title: str, message: str, 
                           related_info: Optional[Dict[str, Any]] = None) -> str:
        """Create a new notification.
        
        Args:
            notification_type: Type of notification
            priority: Priority level
            title: Notification title
            message: Notification message
            related_info: Additional related information
            
        Returns:
            str: Notification ID
        """
        notification_id = str(uuid.uuid4())
        self.notifications[notification_id] = {
            "notification_id": notification_id,
            "type": notification_type,
            "priority": priority,
            "title": title,
            "message": message,
            "related_info": related_info or {},
            "created_at": datetime.now().isoformat(),
            "sent_to": [],
        }
        self.logger.info(f"Created notification {notification_id}: {title}")
        return notification_id
    
    def send_notification(self, notification_id: str, passenger_ids: Optional[List[str]] = None, 
                         channels: Optional[List[NotificationChannel]] = None) -> Dict[str, Any]:
        """Send a notification to specified passengers.
        
        Args:
            notification_id: ID of the notification to send
            passenger_ids: List of passenger IDs to send to (None for all subscribers)
            channels: List of channels to use (None for all available channels)
            
        Returns:
            Dict[str, Any]: Results of the send operation
        """
        if notification_id not in self.notifications:
            self.logger.warning(f"Notification {notification_id} not found")
            return {"success": False, "error": "Notification not found"}
        
        notification = self.notifications[notification_id]
        notification_type = notification["type"]
        
        # Determine target passengers
        targets = passenger_ids if passenger_ids is not None else list(self.subscribers.keys())
        
        # Filter subscribers based on preferences
        eligible_passengers = []
        for passenger_id in targets:
            if passenger_id in self.subscribers:
                preferences = self.subscribers[passenger_id]["preferences"]
                if preferences.get(notification_type, False):
                    eligible_passengers.append(passenger_id)
        
        # Determine channels to use
        use_channels = channels if channels is not None else list(NotificationChannel)
        
        # Send notifications
        results = {
            "success": True,
            "notification_id": notification_id,
            "sent_count": 0,
            "failed_count": 0,
            "details": [],
        }
        
        for passenger_id in eligible_passengers:
            passenger_channels = self.subscribers[passenger_id]["channels"]
            
            for channel in use_channels:
                if channel in passenger_channels and channel in self.channel_handlers:
                    contact = passenger_channels[channel]
                    handler = self.channel_handlers[channel]
                    
                    try:
                        # Prepare notification data
                        notification_data = {
                            **notification,
                            "recipient": passenger_id,
                            "contact": contact,
                            "channel": channel,
                        }
                        
                        # Send notification using the channel handler
                        success = handler(notification_data)
                        
                        # Record result
                        result = {
                            "passenger_id": passenger_id,
                            "channel": channel.name,
                            "success": success,
                        }
                        results["details"].append(result)
                        
                        if success:
                            results["sent_count"] += 1
                            if passenger_id not in notification["sent_to"]:
                                notification["sent_to"].append(passenger_id)
                        else:
                            results["failed_count"] += 1
                            
                    except Exception as e:
                        self.logger.error(f"Error sending notification to {passenger_id} via {channel.name}: {e}")
                        results["failed_count"] += 1
                        results["details"].append({
                            "passenger_id": passenger_id,
                            "channel": channel.name,
                            "success": False,
                            "error": str(e),
                        })
        
        self.logger.info(f"Sent notification {notification_id} to {results['sent_count']} passengers ({results['failed_count']} failed)")
        return results
    
    def send_flight_update(self, flight_number: str, status: str, 
                          estimated_time: Optional[str] = None) -> str:
        """Send a flight update notification.
        
        Args:
            flight_number: Flight number
            status: Flight status (e.g., "On Time", "Delayed", "Boarding")
            estimated_time: Estimated departure/arrival time (if applicable)
            
        Returns:
            str: Notification ID
        """
        title = f"Flight Update: {flight_number}"
        message = f"Your flight {flight_number} is {status}"
        if estimated_time:
            message += f". Estimated time: {estimated_time}"
        
        related_info = {
            "flight_number": flight_number,
            "status": status,
            "estimated_time": estimated_time,
        }
        
        notification_id = self.create_notification(
            notification_type=NotificationType.FLIGHT_UPDATE,
            priority=NotificationPriority.HIGH,
            title=title,
            message=message,
            related_info=related_info,
        )
        
        # In a real implementation, we would determine which passengers are on this flight
        # and send the notification only to them
        # For now, we'll just return the notification ID
        return notification_id
    
    def send_gate_change(self, flight_number: str, new_gate: str, 
                        boarding_time: Optional[str] = None) -> str:
        """Send a gate change notification.
        
        Args:
            flight_number: Flight number
            new_gate: New gate number
            boarding_time: Boarding time (if applicable)
            
        Returns:
            str: Notification ID
        """
        title = f"Gate Change: {flight_number}"
        message = f"Your flight {flight_number} has moved to Gate {new_gate}"
        if boarding_time:
            message += f". Boarding at {boarding_time}"
        
        related_info = {
            "flight_number": flight_number,
            "new_gate": new_gate,
            "boarding_time": boarding_time,
        }
        
        notification_id = self.create_notification(
            notification_type=NotificationType.GATE_CHANGE,
            priority=NotificationPriority.HIGH,
            title=title,
            message=message,
            related_info=related_info,
        )
        
        return notification_id
    
    def send_baggage_update(self, passenger_id: str, bag_tag: str, 
                           status: str, location: str) -> str:
        """Send a baggage status update notification.
        
        Args:
            passenger_id: Passenger ID
            bag_tag: Baggage tag number
            status: Baggage status
            location: Current baggage location
            
        Returns:
            str: Notification ID
        """
        title = "Baggage Update"
        message = f"Your bag ({bag_tag}) is {status} at {location}"
        
        related_info = {
            "bag_tag": bag_tag,
            "status": status,
            "location": location,
        }
        
        notification_id = self.create_notification(
            notification_type=NotificationType.BAGGAGE_STATUS,
            priority=NotificationPriority.MEDIUM,
            title=title,
            message=message,
            related_info=related_info,
        )
        
        # Send only to the specific passenger
        self.send_notification(notification_id, passenger_ids=[passenger_id])
        
        return notification_id
    
    def send_boarding_call(self, flight_number: str, gate: str, 
                          boarding_group: Optional[str] = None) -> str:
        """Send a boarding call notification.
        
        Args:
            flight_number: Flight number
            gate: Gate number
            boarding_group: Boarding group (if applicable)
            
        Returns:
            str: Notification ID
        """
        title = f"Boarding: {flight_number}"
        message = f"Your flight {flight_number} is now boarding at Gate {gate}"
        if boarding_group:
            message += f" for Group {boarding_group}"
        
        related_info = {
            "flight_number": flight_number,
            "gate": gate,
            "boarding_group": boarding_group,
        }
        
        notification_id = self.create_notification(
            notification_type=NotificationType.BOARDING_CALL,
            priority=NotificationPriority.HIGH,
            title=title,
            message=message,
            related_info=related_info,
        )
        
        return notification_id
    
    def get_notification_stats(self) -> Dict[str, Any]:
        """Get statistics about notifications.
        
        Returns:
            Dict[str, Any]: Notification statistics
        """
        # Count notifications by type
        by_type = {}
        for notification_type in NotificationType:
            count = sum(1 for n in self.notifications.values() if n["type"] == notification_type)
            by_type[notification_type.name] = count
        
        # Count notifications by priority
        by_priority = {}
        for priority in NotificationPriority:
            count = sum(1 for n in self.notifications.values() if n["priority"] == priority)
            by_priority[priority.name] = count
        
        return {
            "total_notifications": len(self.notifications),
            "total_subscribers": len(self.subscribers),
            "by_type": by_type,
            "by_priority": by_priority,
        }