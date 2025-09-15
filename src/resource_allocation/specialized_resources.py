from typing import Dict, List, Optional, Any, Set, Tuple, Union
from datetime import datetime, date, time, timedelta
import uuid

from .resource import Resource, ResourceType, ResourceStatus


class GateResource(Resource):
    """Specialized resource class for airport gates."""
    
    def __init__(self, 
                 name: str, 
                 location: str,
                 terminal: str,
                 aircraft_types: List[str] = None,
                 has_jetway: bool = True,
                 status: ResourceStatus = ResourceStatus.AVAILABLE):
        """Initialize a gate resource.
        
        Args:
            name: Gate identifier (e.g., "A1", "B12")
            location: Location in the airport
            terminal: Terminal where the gate is located
            aircraft_types: List of aircraft types that can use this gate
            has_jetway: Whether the gate has a jetway
            status: Initial status of the gate
        """
        attributes = {
            "terminal": terminal,
            "aircraft_types": aircraft_types or [],
            "has_jetway": has_jetway
        }
        
        super().__init__(
            name=name,
            resource_type=ResourceType.GATE,
            location=location,
            capacity=1,  # Gates typically have capacity of 1 aircraft
            status=status,
            attributes=attributes
        )
    
    @property
    def terminal(self) -> str:
        """Get the terminal where the gate is located."""
        return self.attributes["terminal"]
    
    @property
    def aircraft_types(self) -> List[str]:
        """Get the list of aircraft types that can use this gate."""
        return self.attributes["aircraft_types"]
    
    @property
    def has_jetway(self) -> bool:
        """Check if the gate has a jetway."""
        return self.attributes["has_jetway"]
    
    def add_aircraft_type(self, aircraft_type: str) -> None:
        """Add an aircraft type that can use this gate.
        
        Args:
            aircraft_type: Aircraft type to add
        """
        if aircraft_type not in self.aircraft_types:
            self.attributes["aircraft_types"].append(aircraft_type)
            self.last_updated = datetime.now()
    
    def remove_aircraft_type(self, aircraft_type: str) -> bool:
        """Remove an aircraft type from the list of supported types.
        
        Args:
            aircraft_type: Aircraft type to remove
            
        Returns:
            True if removed, False if not found
        """
        if aircraft_type in self.aircraft_types:
            self.attributes["aircraft_types"].remove(aircraft_type)
            self.last_updated = datetime.now()
            return True
        return False
    
    def can_accommodate_aircraft(self, aircraft_type: str) -> bool:
        """Check if the gate can accommodate a specific aircraft type.
        
        Args:
            aircraft_type: Aircraft type to check
            
        Returns:
            True if the gate can accommodate the aircraft type, False otherwise
        """
        return aircraft_type in self.aircraft_types


class CheckInCounterResource(Resource):
    """Specialized resource class for check-in counters."""
    
    def __init__(self, 
                 name: str, 
                 location: str,
                 terminal: str,
                 airlines: List[str] = None,
                 has_baggage_drop: bool = True,
                 has_self_service: bool = False,
                 status: ResourceStatus = ResourceStatus.AVAILABLE):
        """Initialize a check-in counter resource.
        
        Args:
            name: Counter identifier
            location: Location in the airport
            terminal: Terminal where the counter is located
            airlines: List of airlines that can use this counter
            has_baggage_drop: Whether the counter has baggage drop facilities
            has_self_service: Whether the counter has self-service kiosks
            status: Initial status of the counter
        """
        attributes = {
            "terminal": terminal,
            "airlines": airlines or [],
            "has_baggage_drop": has_baggage_drop,
            "has_self_service": has_self_service
        }
        
        super().__init__(
            name=name,
            resource_type=ResourceType.CHECK_IN_COUNTER,
            location=location,
            capacity=3,  # Typical capacity for staff at a counter
            status=status,
            attributes=attributes
        )
    
    @property
    def terminal(self) -> str:
        """Get the terminal where the counter is located."""
        return self.attributes["terminal"]
    
    @property
    def airlines(self) -> List[str]:
        """Get the list of airlines that can use this counter."""
        return self.attributes["airlines"]
    
    @property
    def has_baggage_drop(self) -> bool:
        """Check if the counter has baggage drop facilities."""
        return self.attributes["has_baggage_drop"]
    
    @property
    def has_self_service(self) -> bool:
        """Check if the counter has self-service kiosks."""
        return self.attributes["has_self_service"]
    
    def add_airline(self, airline: str) -> None:
        """Add an airline that can use this counter.
        
        Args:
            airline: Airline to add
        """
        if airline not in self.airlines:
            self.attributes["airlines"].append(airline)
            self.last_updated = datetime.now()
    
    def remove_airline(self, airline: str) -> bool:
        """Remove an airline from the list of supported airlines.
        
        Args:
            airline: Airline to remove
            
        Returns:
            True if removed, False if not found
        """
        if airline in self.airlines:
            self.attributes["airlines"].remove(airline)
            self.last_updated = datetime.now()
            return True
        return False


class SecurityLaneResource(Resource):
    """Specialized resource class for security checkpoint lanes."""
    
    def __init__(self, 
                 name: str, 
                 location: str,
                 checkpoint_id: str,
                 lane_type: str = "standard",
                 has_body_scanner: bool = True,
                 has_x_ray: bool = True,
                 has_explosive_detector: bool = False,
                 status: ResourceStatus = ResourceStatus.AVAILABLE):
        """Initialize a security lane resource.
        
        Args:
            name: Lane identifier
            location: Location in the airport
            checkpoint_id: ID of the security checkpoint this lane belongs to
            lane_type: Type of lane (standard, premium, staff, etc.)
            has_body_scanner: Whether the lane has a body scanner
            has_x_ray: Whether the lane has an X-ray machine
            has_explosive_detector: Whether the lane has an explosive detector
            status: Initial status of the lane
        """
        attributes = {
            "checkpoint_id": checkpoint_id,
            "lane_type": lane_type,
            "has_body_scanner": has_body_scanner,
            "has_x_ray": has_x_ray,
            "has_explosive_detector": has_explosive_detector,
            "processing_rate": 0,  # Passengers per hour
            "current_queue_length": 0
        }
        
        super().__init__(
            name=name,
            resource_type=ResourceType.SECURITY_LANE,
            location=location,
            capacity=4,  # Typical capacity for staff at a security lane
            status=status,
            attributes=attributes
        )
    
    @property
    def checkpoint_id(self) -> str:
        """Get the ID of the security checkpoint this lane belongs to."""
        return self.attributes["checkpoint_id"]
    
    @property
    def lane_type(self) -> str:
        """Get the type of lane."""
        return self.attributes["lane_type"]
    
    @property
    def has_body_scanner(self) -> bool:
        """Check if the lane has a body scanner."""
        return self.attributes["has_body_scanner"]
    
    @property
    def has_x_ray(self) -> bool:
        """Check if the lane has an X-ray machine."""
        return self.attributes["has_x_ray"]
    
    @property
    def has_explosive_detector(self) -> bool:
        """Check if the lane has an explosive detector."""
        return self.attributes["has_explosive_detector"]
    
    @property
    def processing_rate(self) -> int:
        """Get the processing rate (passengers per hour)."""
        return self.attributes["processing_rate"]
    
    @property
    def current_queue_length(self) -> int:
        """Get the current queue length."""
        return self.attributes["current_queue_length"]
    
    def update_processing_rate(self, rate: int) -> None:
        """Update the processing rate.
        
        Args:
            rate: New processing rate (passengers per hour)
        """
        self.attributes["processing_rate"] = rate
        self.last_updated = datetime.now()
    
    def update_queue_length(self, length: int) -> None:
        """Update the current queue length.
        
        Args:
            length: New queue length
        """
        self.attributes["current_queue_length"] = length
        self.last_updated = datetime.now()
    
    def estimate_wait_time(self) -> float:
        """Estimate the wait time based on queue length and processing rate.
        
        Returns:
            Estimated wait time in minutes
        """
        if self.processing_rate <= 0:
            return 0.0
        
        return (self.current_queue_length / self.processing_rate) * 60.0


class BaggageCarouselResource(Resource):
    """Specialized resource class for baggage carousels."""
    
    def __init__(self, 
                 name: str, 
                 location: str,
                 terminal: str,
                 carousel_type: str = "standard",
                 capacity_bags_per_hour: int = 1000,
                 status: ResourceStatus = ResourceStatus.AVAILABLE):
        """Initialize a baggage carousel resource.
        
        Args:
            name: Carousel identifier
            location: Location in the airport
            terminal: Terminal where the carousel is located
            carousel_type: Type of carousel
            capacity_bags_per_hour: Capacity in bags per hour
            status: Initial status of the carousel
        """
        attributes = {
            "terminal": terminal,
            "carousel_type": carousel_type,
            "capacity_bags_per_hour": capacity_bags_per_hour,
            "current_flight_assignments": [],
            "current_load": 0
        }
        
        super().__init__(
            name=name,
            resource_type=ResourceType.BAGGAGE_CAROUSEL,
            location=location,
            capacity=1,  # Carousels are typically assigned to one flight at a time
            status=status,
            attributes=attributes
        )
    
    @property
    def terminal(self) -> str:
        """Get the terminal where the carousel is located."""
        return self.attributes["terminal"]
    
    @property
    def carousel_type(self) -> str:
        """Get the type of carousel."""
        return self.attributes["carousel_type"]
    
    @property
    def capacity_bags_per_hour(self) -> int:
        """Get the capacity in bags per hour."""
        return self.attributes["capacity_bags_per_hour"]
    
    @property
    def current_flight_assignments(self) -> List[str]:
        """Get the current flight assignments."""
        return self.attributes["current_flight_assignments"]
    
    @property
    def current_load(self) -> int:
        """Get the current load (bags per hour)."""
        return self.attributes["current_load"]
    
    def assign_flight(self, flight_id: str) -> bool:
        """Assign a flight to this carousel.
        
        Args:
            flight_id: ID of the flight to assign
            
        Returns:
            True if assignment was successful, False if carousel is at capacity
        """
        if len(self.current_flight_assignments) >= self.capacity:
            return False
        
        if flight_id not in self.current_flight_assignments:
            self.attributes["current_flight_assignments"].append(flight_id)
            self.last_updated = datetime.now()
        
        return True
    
    def remove_flight(self, flight_id: str) -> bool:
        """Remove a flight assignment from this carousel.
        
        Args:
            flight_id: ID of the flight to remove
            
        Returns:
            True if removal was successful, False if flight not assigned
        """
        if flight_id in self.current_flight_assignments:
            self.attributes["current_flight_assignments"].remove(flight_id)
            self.last_updated = datetime.now()
            return True
        return False
    
    def update_load(self, load: int) -> None:
        """Update the current load.
        
        Args:
            load: New load (bags per hour)
        """
        self.attributes["current_load"] = load
        self.last_updated = datetime.now()
    
    def get_utilization_percentage(self) -> float:
        """Calculate the current utilization percentage.
        
        Returns:
            Utilization percentage (0-100)
        """
        if self.capacity_bags_per_hour <= 0:
            return 0.0
        
        return min(100.0, (self.current_load / self.capacity_bags_per_hour) * 100.0)


class VehicleResource(Resource):
    """Specialized resource class for airport vehicles."""
    
    def __init__(self, 
                 name: str, 
                 location: str,
                 vehicle_type: str,
                 license_plate: str = "",
                 capacity_passengers: int = 0,
                 capacity_cargo_kg: float = 0.0,
                 fuel_type: str = "diesel",
                 status: ResourceStatus = ResourceStatus.AVAILABLE):
        """Initialize a vehicle resource.
        
        Args:
            name: Vehicle identifier
            location: Current location in the airport
            vehicle_type: Type of vehicle (bus, tug, fuel truck, etc.)
            license_plate: License plate number
            capacity_passengers: Passenger capacity
            capacity_cargo_kg: Cargo capacity in kg
            fuel_type: Type of fuel
            status: Initial status of the vehicle
        """
        attributes = {
            "vehicle_type": vehicle_type,
            "license_plate": license_plate,
            "capacity_passengers": capacity_passengers,
            "capacity_cargo_kg": capacity_cargo_kg,
            "fuel_type": fuel_type,
            "fuel_level": 100.0,  # Percentage
            "mileage": 0.0,  # km
            "last_maintenance_date": datetime.now().isoformat(),
            "assigned_driver": None
        }
        
        super().__init__(
            name=name,
            resource_type=ResourceType.VEHICLE,
            location=location,
            capacity=1,  # Vehicles typically have capacity of 1 driver/operator
            status=status,
            attributes=attributes
        )
    
    @property
    def vehicle_type(self) -> str:
        """Get the type of vehicle."""
        return self.attributes["vehicle_type"]
    
    @property
    def license_plate(self) -> str:
        """Get the license plate number."""
        return self.attributes["license_plate"]
    
    @property
    def capacity_passengers(self) -> int:
        """Get the passenger capacity."""
        return self.attributes["capacity_passengers"]
    
    @property
    def capacity_cargo_kg(self) -> float:
        """Get the cargo capacity in kg."""
        return self.attributes["capacity_cargo_kg"]
    
    @property
    def fuel_type(self) -> str:
        """Get the type of fuel."""
        return self.attributes["fuel_type"]
    
    @property
    def fuel_level(self) -> float:
        """Get the current fuel level as a percentage."""
        return self.attributes["fuel_level"]
    
    @property
    def mileage(self) -> float:
        """Get the current mileage in km."""
        return self.attributes["mileage"]
    
    @property
    def last_maintenance_date(self) -> datetime:
        """Get the date of the last maintenance."""
        return datetime.fromisoformat(self.attributes["last_maintenance_date"])
    
    @property
    def assigned_driver(self) -> Optional[str]:
        """Get the ID of the assigned driver."""
        return self.attributes["assigned_driver"]
    
    def update_fuel_level(self, level: float) -> None:
        """Update the fuel level.
        
        Args:
            level: New fuel level as a percentage (0-100)
        """
        self.attributes["fuel_level"] = max(0.0, min(100.0, level))
        self.last_updated = datetime.now()
    
    def update_mileage(self, mileage: float) -> None:
        """Update the mileage.
        
        Args:
            mileage: New mileage in km
        """
        self.attributes["mileage"] = max(0.0, mileage)
        self.last_updated = datetime.now()
    
    def record_maintenance(self) -> None:
        """Record that maintenance was performed today."""
        self.attributes["last_maintenance_date"] = datetime.now().isoformat()
        self.last_updated = datetime.now()
    
    def assign_driver(self, driver_id: str) -> None:
        """Assign a driver to this vehicle.
        
        Args:
            driver_id: ID of the driver to assign
        """
        self.attributes["assigned_driver"] = driver_id
        self.last_updated = datetime.now()
    
    def remove_driver(self) -> None:
        """Remove the assigned driver."""
        self.attributes["assigned_driver"] = None
        self.last_updated = datetime.now()
    
    def needs_refueling(self) -> bool:
        """Check if the vehicle needs refueling.
        
        Returns:
            True if fuel level is below 20%, False otherwise
        """
        return self.fuel_level < 20.0
    
    def needs_maintenance(self, maintenance_interval_km: float = 5000.0) -> bool:
        """Check if the vehicle needs maintenance based on mileage.
        
        Args:
            maintenance_interval_km: Maintenance interval in km
            
        Returns:
            True if maintenance is needed, False otherwise
        """
        last_maintenance_mileage = self.attributes.get("last_maintenance_mileage", 0.0)
        return (self.mileage - last_maintenance_mileage) >= maintenance_interval_km