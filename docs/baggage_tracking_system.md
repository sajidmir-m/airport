# Baggage Tracking System Documentation

## Overview

The Baggage Tracking System is a comprehensive solution for tracking baggage throughout an airport, from check-in to pickup. It provides real-time monitoring of baggage location, status updates, and equipment management.

## Core Components

### BaggageTracker

The central component that manages the entire baggage tracking system. It integrates all other components and provides a unified interface for tracking baggage.

**Key Features:**
- Create and manage baggage tags
- Track baggage events throughout the journey
- Search for baggage based on various criteria
- Report missing and found baggage
- Monitor equipment status
- Store and retrieve tracking data

**Usage Example:**
```python
from src.baggage_tracking.baggage_tracker import BaggageTracker

# Initialize the tracker
tracker = BaggageTracker(data_directory="/path/to/data")

# Create a baggage tag
tag = tracker.create_baggage_tag(
    passenger_name="John Doe",
    flight_number="AA123",
    origin="JFK",
    destination="LAX",
    pnr="ABC123",
    weight=23.5,
    dimensions={"width": 55, "height": 40, "depth": 20},
    special_handling=["FRAGILE"]
)

# Search for baggage
results = tracker.search_baggage(passenger_name="John", flight_number="AA123")

# Get baggage history
history = tracker.get_baggage_history(tag.tag_id)

# Report missing baggage
tracker.report_missing_baggage(
    tag_id=tag.tag_id,
    location="LAX",
    details={"reported_by": "Passenger"}
)
```

### BaggageTag

Represents a physical baggage tag attached to a passenger's luggage.

**Key Features:**
- Unique tag ID generation
- Passenger and flight information
- Baggage properties (weight, dimensions)
- Special handling instructions
- Current status and location tracking

**Usage Example:**
```python
from src.baggage_tracking.baggage_tag import BaggageTag

# Create a baggage tag
tag = BaggageTag(
    passenger_name="Jane Smith",
    flight_number="BA456",
    origin="LHR",
    destination="SFO",
    pnr="XYZ789",
    weight=18.2,
    dimensions={"width": 45, "height": 35, "depth": 20},
    special_handling=["PRIORITY"]
)

# Update tag status
tag.update_status("LOADED", "GATE_12")

# Add special handling
tag.add_special_handling("FRAGILE")
```

### BaggageEvent

Represents an event in the baggage journey, such as check-in, security screening, or loading.

**Key Features:**
- Various event types (CHECK_IN, SECURITY_SCREENING, etc.)
- Timestamp and location tracking
- Additional event details
- Serialization to/from dictionary

**Usage Example:**
```python
from src.baggage_tracking.baggage_event import BaggageEvent, BaggageEventType
from datetime import datetime

# Create a baggage event
event = BaggageEvent(
    bag_tag_id="JFK-LAX-230501-123456",
    event_type=BaggageEventType.SECURITY_SCREENING,
    location="TERMINAL_4_SECURITY",
    timestamp=datetime.now(),
    details={"scanner_id": "SEC-T4-05", "result": "CLEARED"}
)

# Convert to dictionary
event_dict = event.to_dict()

# Create from dictionary
reconstructed_event = BaggageEvent.from_dict(event_dict)
```

### BaggageScanner

Represents a physical scanner used to scan baggage tags and record events.

**Key Features:**
- Scan baggage and create events
- Track scanner statistics
- Monitor scanner status
- Report and handle errors

**Usage Example:**
```python
from src.baggage_tracking.baggage_scanner import BaggageScanner
from src.baggage_tracking.baggage_event import BaggageEventType

# Create a scanner
scanner = BaggageScanner(
    location="CHECK_IN_COUNTER_5",
    scanner_type="STANDARD"
)

# Scan baggage
event = scanner.scan_baggage(
    bag_tag=tag,
    event_type=BaggageEventType.CHECK_IN,
    details={"counter": "5", "agent": "A12345"}
)

# Report an error
scanner.report_error(
    error_type="CONNECTIVITY",
    error_details={"message": "Network connection lost"}
)

# Perform maintenance
scanner.perform_maintenance()
```

### BaggageSorter

Represents a baggage sorting system that routes baggage to the correct destination.

**Key Features:**
- Sort baggage to appropriate destinations
- Track sorter capacity and load
- Monitor sorter status
- Register scanners for automatic event handling

**Usage Example:**
```python
from src.baggage_tracking.baggage_sorter import BaggageSorter

# Create a sorter
sorter = BaggageSorter(
    location="MAIN_TERMINAL",
    capacity=1000
)

# Register a scanner
sorter.register_scanner(scanner)

# Sort baggage
event = sorter.sort_baggage(tag)

# Reset load counter
sorter.reset_load()

# Get statistics
stats = sorter.get_statistics()
```

### BaggageCarousel

Represents a baggage claim carousel where passengers pick up their baggage.

**Key Features:**
- Assign flights to carousels
- Track baggage on the carousel
- Monitor carousel capacity and load
- Register scanners for automatic event handling

**Usage Example:**
```python
from src.baggage_tracking.baggage_carousel import BaggageCarousel

# Create a carousel
carousel = BaggageCarousel(
    location="ARRIVALS_TERMINAL_1",
    carousel_number=3,
    capacity=100
)

# Assign a flight
carousel.assign_flight("AA123")

# Add baggage to carousel
event = carousel.add_baggage(tag)

# Remove baggage from carousel
event = carousel.remove_baggage(tag)
```

## Integration with Other Systems

The Baggage Tracking System is designed to integrate with other airport systems:

### Passenger Interface

Integrates with the Passenger Interface system to provide baggage status updates to passengers through displays, mobile apps, and kiosks.

```python
from src.passenger_interface.interface_manager import PassengerInterfaceManager
from src.baggage_tracking.baggage_tracker import BaggageTracker

# Initialize systems
interface_manager = PassengerInterfaceManager(config_path="/path/to/config.json")
tracker = BaggageTracker(data_directory="/path/to/data")

# When baggage status changes
tag = tracker.get_baggage_tag("JFK-LAX-230501-123456")
history = tracker.get_baggage_history(tag.tag_id)
latest_event = history[-1]

# Update passenger interface
interface_manager.update_baggage_information({
    "passenger_name": tag.passenger_name,
    "bag_tag": tag.tag_id,
    "status": tag.status,
    "location": tag.current_location,
    "last_update": latest_event.timestamp.isoformat()
})
```

### Flight Management

Integrates with the Flight Management system to associate baggage with flights and handle flight changes.

### Security Systems

Integrates with Security Systems to flag suspicious baggage and track security screening results.

## Best Practices

1. **Regular Data Backup**: Ensure the baggage tracking data is regularly backed up to prevent data loss.

2. **Equipment Maintenance**: Regularly check the status of scanners, sorters, and carousels and perform maintenance as needed.

3. **Error Handling**: Implement proper error handling to deal with equipment failures, network issues, and other potential problems.

4. **Performance Optimization**: For large airports with high baggage volumes, consider optimizing the data storage and retrieval mechanisms.

5. **Security**: Implement proper authentication and authorization to ensure only authorized personnel can access and modify baggage tracking data.

## Troubleshooting

### Common Issues

1. **Missing Baggage Events**: If baggage events are missing, check the scanner connectivity and ensure the event callback is properly registered.

2. **Incorrect Baggage Status**: If baggage status is incorrect, check the event history to identify where the status update might have failed.

3. **Equipment Errors**: If equipment is reporting errors, check the physical equipment and network connectivity, then perform maintenance if needed.

### Logging

The system logs important events and errors to help with troubleshooting. Check the logs for detailed information about system operation and errors.

## Future Enhancements

1. **Real-time Tracking**: Implement real-time tracking using RFID or GPS technology.

2. **Mobile App Integration**: Develop a mobile app for passengers to track their baggage in real-time.

3. **Predictive Analytics**: Use machine learning to predict baggage handling issues before they occur.

4. **Automated Routing**: Implement automated routing based on flight schedules and baggage properties.

5. **Blockchain Integration**: Use blockchain technology to create an immutable record of baggage handling events.