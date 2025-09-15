# Passenger Interface API Documentation

## Overview

The Passenger Interface API provides a unified interface for managing all passenger-facing components in the smart airport system. This includes display systems, mobile applications, self-service kiosks, and notification systems.

## Components

### PassengerInterfaceManager

The central manager class that coordinates all passenger interface components.

```python
from src.passenger_interface.interface_manager import PassengerInterfaceManager

# Initialize the manager
manager = PassengerInterfaceManager(config_path="path/to/config.json")
```

#### Methods

##### Flight Information

```python
# Update flight information across all interfaces
success = manager.update_flight_information([
    {
        "flight_number": "AA123",
        "status": "On Time",
        "departure_time": "2023-06-15T14:30:00",
        "arrival_time": "2023-06-15T16:45:00",
        "gate": "B12",
        "status_change": True
    }
])
```

##### Baggage Information

```python
# Update baggage information across all interfaces
success = manager.update_baggage_information([
    {
        "bag_tag": "BA123456",
        "passenger_name": "John Doe",
        "status": "Arrived",
        "location": "Carousel 5",
        "carousel": "5",
        "status_change": True
    }
])
```

##### Gate Changes

```python
# Handle gate change across all interfaces
success = manager.handle_gate_change(
    flight_number="AA123",
    new_gate="C15",
    departure_time="2023-06-15T15:30:00"
)
```

##### Boarding Calls

```python
# Handle boarding call across all interfaces
success = manager.handle_boarding_call(
    flight_number="AA123",
    gate="C15",
    boarding_status="Now Boarding",
    priority_group="Group 1"
)
```

##### Emergency Situations

```python
# Handle emergency situation across all interfaces
success = manager.handle_emergency_situation(
    message="Weather alert: Severe thunderstorm warning",
    severity="high"  # Options: low, medium, high, critical
)
```

##### Status Information

```python
# Get status of all passenger interface components
status = manager.get_interface_status()
```

### PassengerDisplaySystem

Manages all passenger-facing displays throughout the airport.

```python
from src.passenger_interface.passenger_display import PassengerDisplaySystem, DisplayType

# Initialize the display system
display_system = PassengerDisplaySystem()
```

#### Methods

```python
# Register a new display
display_id = display_system.register_display(
    display_type=DisplayType.FLIGHT_INFO,
    location="Terminal A, Gate 12",
    resolution="1920x1080"
)

# Update display content
display_system.update_display_content(
    display_id=display_id,
    content={"title": "Flight Information", "data": flight_data}
)

# Get display content
content = display_system.get_display_content(display_id)

# Get display status
status = display_system.get_display_status(display_id)

# Update flight information on relevant displays
display_system.update_flight_information(flight_data)

# Update baggage information on relevant displays
display_system.update_baggage_information(baggage_data)

# Display emergency message on all displays
display_system.display_emergency_message(
    message="Emergency evacuation required",
    severity="high"
)
```

### PassengerMobileApp

Manages the mobile application interface for passengers.

```python
from src.passenger_interface.mobile_app import PassengerMobileApp, AppFeature

# Initialize the mobile app
mobile_app = PassengerMobileApp()
```

#### Methods

```python
# Register a new user
user_id = mobile_app.register_user(
    user_data={"name": "John Doe", "email": "john@example.com"}
)

# Create a new session
session_id = mobile_app.create_session(
    user_id=user_id,
    device_info={"device_type": "iOS", "app_version": "2.1.0"}
)

# End a session
mobile_app.end_session(session_id)

# Get flight information
flight_info = mobile_app.get_flight_info(
    session_id=session_id,
    flight_number="AA123"  # Optional
)

# Track baggage
baggage_status = mobile_app.track_baggage(
    session_id=session_id,
    bag_tag="BA123456"
)

# Get boarding pass
boarding_pass = mobile_app.get_boarding_pass(
    session_id=session_id,
    pnr="ABC123"
)
```

### PassengerKiosk

Manages self-service kiosks throughout the airport.

```python
from src.passenger_interface.kiosk import PassengerKiosk, KioskFunction

# Initialize the kiosk system
kiosk = PassengerKiosk()
```

#### Methods

```python
# Register a new kiosk
kiosk_id = kiosk.register_kiosk(
    location="Terminal B, Near Gate 5",
    terminal="B",
    functions=[KioskFunction.CHECK_IN, KioskFunction.BOARDING_PASS]
)

# Start a new session
session_id = kiosk.start_session(kiosk_id)

# End a session
kiosk.end_session(session_id)

# Process check-in
check_in_result = kiosk.process_check_in(
    session_id=session_id,
    pnr="ABC123",
    passenger_details={"name": "John Doe", "passport": "P123456"}
)

# Print boarding pass
boarding_pass = kiosk.print_boarding_pass(
    session_id=session_id,
    pnr="ABC123"
)

# Print baggage tag
bag_tag = kiosk.print_baggage_tag(
    session_id=session_id,
    pnr="ABC123",
    baggage_details={"weight": 23, "dimensions": "56x45x25"}
)
```

### PassengerNotificationSystem

Manages notifications to passengers across various channels.

```python
from src.passenger_interface.notification import (
    PassengerNotificationSystem,
    NotificationType,
    NotificationPriority,
    NotificationChannel
)

# Initialize the notification system
notification_system = PassengerNotificationSystem()
```

#### Methods

```python
# Register a subscriber
subscriber_id = notification_system.register_subscriber(
    contact_info={
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+1234567890"
    },
    preferred_channels=[NotificationChannel.MOBILE_PUSH, NotificationChannel.EMAIL],
    notification_preferences={
        NotificationType.FLIGHT_UPDATE.value: True,
        NotificationType.GATE_CHANGE.value: True,
        NotificationType.BAGGAGE_UPDATE.value: True
    }
)

# Unregister a subscriber
notification_system.unregister_subscriber(subscriber_id)

# Update subscriber preferences
notification_system.update_preferences(
    subscriber_id=subscriber_id,
    notification_preferences={
        NotificationType.FLIGHT_UPDATE.value: False
    }
)

# Create and send a notification
notification_id = notification_system.create_notification(
    notification_type=NotificationType.FLIGHT_UPDATE,
    subject="Flight AA123 Status Update",
    message="Your flight AA123 is now boarding at Gate C15.",
    priority=NotificationPriority.HIGH,
    channels=[NotificationChannel.MOBILE_PUSH, NotificationChannel.SMS]
)

# Send flight update notification
notification_system.send_flight_update(
    flight_number="AA123",
    status="Boarding",
    departure_time="2023-06-15T15:30:00",
    arrival_time="2023-06-15T17:45:00",
    gate="C15"
)

# Send gate change notification
notification_system.send_gate_change(
    flight_number="AA123",
    new_gate="C15",
    departure_time="2023-06-15T15:30:00"
)

# Send baggage update notification
notification_system.send_baggage_update(
    passenger_name="John Doe",
    bag_tag="BA123456",
    status="Arrived",
    location="Carousel 5",
    carousel="5"
)

# Send boarding call notification
notification_system.send_boarding_call(
    flight_number="AA123",
    gate="C15",
    boarding_status="Now Boarding",
    priority_group="Group 1"
)

# Send emergency notification
notification_system.send_emergency_notification(
    message="Weather alert: Severe thunderstorm warning",
    severity="high",
    channels=[NotificationChannel.MOBILE_PUSH.value, NotificationChannel.SMS.value]
)

# Get notification statistics
stats = notification_system.get_notification_stats()
```

## Event System

The event system enables real-time communication between different components.

```python
from src.passenger_interface.events import EventBus, Event, EventType

# Get the singleton instance of the event bus
event_bus = EventBus()

# Subscribe to events
event_bus.subscribe(EventType.FLIGHT_UPDATE, handler_function)

# Publish an event
event_bus.publish(Event(
    event_type=EventType.FLIGHT_UPDATE,
    data={"flight_data": flight_data},
    source="flight_system"
))

# Unsubscribe from events
event_bus.unsubscribe(EventType.FLIGHT_UPDATE, handler_function)
```

## Configuration System

The configuration system provides a unified way to manage settings for all passenger interface components.

```python
from src.passenger_interface.config import PassengerInterfaceConfig

# Initialize the configuration system
config = PassengerInterfaceConfig(config_path="path/to/config.json")

# Get a configuration value
display_refresh_rate = config.get("display.refresh_rate")

# Set a configuration value
config.set("notification.default_priority", "medium")

# Save configuration changes
config.save()
```

## Data Validation

The data validation system ensures that all input data meets the required format and constraints.

```python
from src.passenger_interface.validation import DataValidator

# Initialize the validator
validator = DataValidator()

# Validate required fields
validator.validate_required(data, ["flight_number", "status"])

# Validate string properties
validator.validate_string("AA123", "flight_number", min_length=2, max_length=6)

# Validate flight number format
validator.validate_flight_number("AA123")

# Validate email format
validator.validate_email("john@example.com")

# Validate phone number format
validator.validate_phone("+1234567890")

# Validate datetime format
validator.validate_datetime("2023-06-15T15:30:00", "departure_time")
```

## Exception Handling

The exception system provides a structured way to handle errors in the passenger interface components.

```python
from src.passenger_interface.exceptions import (
    PassengerInterfaceError,
    ValidationError,
    AuthenticationError,
    ResourceNotFoundError,
    DisplayError,
    KioskError,
    MobileAppError,
    NotificationError,
    ConfigurationError,
    IntegrationError,
    ExternalServiceError
)

try:
    # Code that might raise an exception
    manager.update_flight_information(flight_data)
except ValidationError as e:
    # Handle validation error
    print(f"Validation error: {str(e)}")
except NotificationError as e:
    # Handle notification error
    print(f"Notification error: {str(e)}")
except PassengerInterfaceError as e:
    # Handle any passenger interface error
    print(f"Error: {str(e)}")
```

## Integration with Other Systems

The passenger interface components can be integrated with other systems in the smart airport ecosystem:

- **Flight Information System**: Provides real-time flight data for displays and notifications.
- **Baggage Handling System**: Provides baggage tracking information.
- **Check-in System**: Integrates with kiosks for passenger check-in.
- **Security System**: Provides security alerts for emergency notifications.
- **Weather System**: Provides weather alerts for emergency notifications.

## Best Practices

1. **Error Handling**: Always handle exceptions appropriately to ensure graceful degradation of services.
2. **Validation**: Validate all input data before processing to prevent errors and security issues.
3. **Configuration**: Use the configuration system to manage settings instead of hardcoding values.
4. **Events**: Use the event system for loose coupling between components.
5. **Testing**: Write unit tests for all components to ensure reliability.
6. **Logging**: Use the logging system to track errors and important events.
7. **Security**: Protect sensitive passenger information and follow data protection regulations.
8. **Performance**: Optimize performance for high-traffic scenarios, especially for displays and notifications.
9. **Accessibility**: Ensure that all interfaces are accessible to passengers with disabilities.
10. **Internationalization**: Support multiple languages for passenger-facing interfaces.