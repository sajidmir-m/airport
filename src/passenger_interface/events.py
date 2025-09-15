"""Event system for Passenger Interface components.

This module provides an event system for real-time updates between
passenger interface components.
"""

from typing import Dict, List, Any, Callable, Optional, Set
import logging
from enum import Enum, auto
import uuid
from datetime import datetime


class EventType(Enum):
    """Types of events in the passenger interface system."""
    FLIGHT_UPDATE = auto()
    GATE_CHANGE = auto()
    BAGGAGE_UPDATE = auto()
    BOARDING_CALL = auto()
    EMERGENCY_ALERT = auto()
    DISPLAY_UPDATE = auto()
    KIOSK_STATUS_CHANGE = auto()
    USER_SESSION_CHANGE = auto()
    NOTIFICATION_SENT = auto()
    SYSTEM_STATUS_CHANGE = auto()


class Event:
    """Event class for the event system."""
    
    def __init__(self, event_type: EventType, data: Dict[str, Any], source: str):
        """Initialize an event.
        
        Args:
            event_type: Type of the event
            data: Event data
            source: Source component that generated the event
        """
        self.event_id = str(uuid.uuid4())
        self.event_type = event_type
        self.data = data
        self.source = source
        self.timestamp = datetime.now().isoformat()
    
    def __str__(self) -> str:
        return f"Event({self.event_type}, source={self.source}, id={self.event_id})"


class EventHandler:
    """Handler for processing events."""
    
    def __init__(self, callback: Callable[[Event], None], event_types: Optional[List[EventType]] = None):
        """Initialize an event handler.
        
        Args:
            callback: Callback function to handle events
            event_types: Optional list of event types to handle (None for all)
        """
        self.handler_id = str(uuid.uuid4())
        self.callback = callback
        self.event_types = set(event_types) if event_types else None
    
    def can_handle(self, event: Event) -> bool:
        """Check if this handler can handle the given event.
        
        Args:
            event: Event to check
            
        Returns:
            bool: True if this handler can handle the event
        """
        return self.event_types is None or event.event_type in self.event_types
    
    def handle(self, event: Event) -> None:
        """Handle an event.
        
        Args:
            event: Event to handle
        """
        self.callback(event)


class EventBus:
    """Event bus for publishing and subscribing to events."""
    
    _instance = None
    
    def __new__(cls):
        """Create a singleton instance of the event bus."""
        if cls._instance is None:
            cls._instance = super(EventBus, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize the event bus."""
        if self._initialized:
            return
        
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.handlers: Dict[str, EventHandler] = {}
        self.event_history: List[Event] = []
        self.max_history_size = 1000
        self._initialized = True
        self.logger.info("Event Bus initialized")
    
    def publish(self, event: Event) -> None:
        """Publish an event to all subscribers.
        
        Args:
            event: Event to publish
        """
        self.logger.debug(f"Publishing event: {event}")
        
        # Add to history
        self.event_history.append(event)
        if len(self.event_history) > self.max_history_size:
            self.event_history.pop(0)
        
        # Notify handlers
        for handler in self.handlers.values():
            if handler.can_handle(event):
                try:
                    handler.handle(event)
                except Exception as e:
                    self.logger.error(f"Error in event handler {handler.handler_id}: {str(e)}")
    
    def subscribe(self, callback: Callable[[Event], None], 
                 event_types: Optional[List[EventType]] = None) -> str:
        """Subscribe to events.
        
        Args:
            callback: Callback function to handle events
            event_types: Optional list of event types to subscribe to (None for all)
            
        Returns:
            str: Handler ID for unsubscribing
        """
        handler = EventHandler(callback, event_types)
        self.handlers[handler.handler_id] = handler
        
        type_str = "all events" if event_types is None else f"events: {[et.name for et in event_types]}"
        self.logger.debug(f"Subscribed handler {handler.handler_id} to {type_str}")
        
        return handler.handler_id
    
    def unsubscribe(self, handler_id: str) -> bool:
        """Unsubscribe from events.
        
        Args:
            handler_id: Handler ID returned from subscribe
            
        Returns:
            bool: True if successfully unsubscribed
        """
        if handler_id in self.handlers:
            del self.handlers[handler_id]
            self.logger.debug(f"Unsubscribed handler {handler_id}")
            return True
        
        self.logger.warning(f"Handler {handler_id} not found for unsubscribe")
        return False
    
    def get_recent_events(self, event_types: Optional[List[EventType]] = None, 
                         limit: int = 10) -> List[Event]:
        """Get recent events from history.
        
        Args:
            event_types: Optional list of event types to filter by
            limit: Maximum number of events to return
            
        Returns:
            List[Event]: List of recent events
        """
        if event_types is None:
            filtered_events = self.event_history
        else:
            event_type_set = set(event_types)
            filtered_events = [e for e in self.event_history if e.event_type in event_type_set]
        
        return filtered_events[-limit:]