from typing import Dict, Any, Optional, List
import uuid
from datetime import datetime, timedelta


class Route:
    """Class representing a flight route in the airport system."""
    
    def __init__(self, 
                 origin: str,
                 destination: str,
                 distance: float,  # in kilometers
                 typical_duration: timedelta,
                 route_id: Optional[str] = None):
        """Initialize a new route.
        
        Args:
            origin: The origin airport code
            destination: The destination airport code
            distance: The distance between airports in kilometers
            typical_duration: The typical flight duration
            route_id: Unique identifier for the route (generated if not provided)
        """
        self.route_id = route_id or str(uuid.uuid4())
        self.origin = origin
        self.destination = destination
        self.distance = distance
        self.typical_duration = typical_duration
        self.airlines: List[str] = []  # List of airline codes that fly this route
        self.average_delay = timedelta(minutes=0)  # Average delay on this route
        self.delay_history: List[timedelta] = []  # History of delays for calculating average
        self.seasonal_adjustments: Dict[str, timedelta] = {}  # Seasonal adjustments to duration
        self.weather_impact: Dict[str, float] = {}  # Impact of different weather conditions (multiplier)
        self.alternate_airports: Dict[str, str] = {}  # Alternate airports for destination
        self.waypoints: List[str] = []  # List of waypoints along the route
        self.notes = ""
        self.last_updated = datetime.now()
    
    def add_airline(self, airline_code: str) -> None:
        """Add an airline that flies this route.
        
        Args:
            airline_code: The airline code to add
        """
        if airline_code not in self.airlines:
            self.airlines.append(airline_code)
            self.last_updated = datetime.now()
    
    def remove_airline(self, airline_code: str) -> bool:
        """Remove an airline from the list that flies this route.
        
        Args:
            airline_code: The airline code to remove
            
        Returns:
            True if the airline was removed, False if not found
        """
        if airline_code in self.airlines:
            self.airlines.remove(airline_code)
            self.last_updated = datetime.now()
            return True
        return False
    
    def record_delay(self, delay: timedelta) -> None:
        """Record a delay for this route and update the average.
        
        Args:
            delay: The delay duration
        """
        self.delay_history.append(delay)
        
        # Recalculate average delay
        total_delay = sum((d.total_seconds() for d in self.delay_history), 0)
        avg_delay_seconds = total_delay / len(self.delay_history)
        self.average_delay = timedelta(seconds=avg_delay_seconds)
        
        self.last_updated = datetime.now()
    
    def add_seasonal_adjustment(self, season: str, adjustment: timedelta) -> None:
        """Add a seasonal adjustment to the typical duration.
        
        Args:
            season: The season identifier (e.g., "WINTER", "SUMMER")
            adjustment: The adjustment to add to the typical duration
        """
        self.seasonal_adjustments[season] = adjustment
        self.last_updated = datetime.now()
    
    def remove_seasonal_adjustment(self, season: str) -> bool:
        """Remove a seasonal adjustment.
        
        Args:
            season: The season identifier to remove
            
        Returns:
            True if the adjustment was removed, False if not found
        """
        if season in self.seasonal_adjustments:
            del self.seasonal_adjustments[season]
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_weather_impact(self, weather_condition: str, impact_multiplier: float) -> None:
        """Add the impact of a weather condition on flight duration.
        
        Args:
            weather_condition: The weather condition (e.g., "THUNDERSTORM", "SNOW")
            impact_multiplier: The multiplier for the typical duration (1.0 = no impact)
        """
        self.weather_impact[weather_condition] = impact_multiplier
        self.last_updated = datetime.now()
    
    def remove_weather_impact(self, weather_condition: str) -> bool:
        """Remove a weather impact factor.
        
        Args:
            weather_condition: The weather condition to remove
            
        Returns:
            True if the weather impact was removed, False if not found
        """
        if weather_condition in self.weather_impact:
            del self.weather_impact[weather_condition]
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_alternate_airport(self, condition: str, airport_code: str) -> None:
        """Add an alternate airport for specific conditions.
        
        Args:
            condition: The condition requiring an alternate airport
            airport_code: The alternate airport code
        """
        self.alternate_airports[condition] = airport_code
        self.last_updated = datetime.now()
    
    def remove_alternate_airport(self, condition: str) -> bool:
        """Remove an alternate airport.
        
        Args:
            condition: The condition to remove the alternate airport for
            
        Returns:
            True if the alternate airport was removed, False if not found
        """
        if condition in self.alternate_airports:
            del self.alternate_airports[condition]
            self.last_updated = datetime.now()
            return True
        return False
    
    def add_waypoint(self, waypoint: str) -> None:
        """Add a waypoint to the route.
        
        Args:
            waypoint: The waypoint identifier
        """
        self.waypoints.append(waypoint)
        self.last_updated = datetime.now()
    
    def remove_waypoint(self, waypoint: str) -> bool:
        """Remove a waypoint from the route.
        
        Args:
            waypoint: The waypoint identifier to remove
            
        Returns:
            True if the waypoint was removed, False if not found
        """
        if waypoint in self.waypoints:
            self.waypoints.remove(waypoint)
            self.last_updated = datetime.now()
            return True
        return False
    
    def calculate_adjusted_duration(self, season: Optional[str] = None, 
                                   weather_conditions: Optional[List[str]] = None) -> timedelta:
        """Calculate the adjusted duration based on season and weather conditions.
        
        Args:
            season: The current season, if applicable
            weather_conditions: List of current weather conditions, if applicable
            
        Returns:
            The adjusted flight duration
        """
        adjusted_duration = self.typical_duration
        
        # Apply seasonal adjustment if applicable
        if season and season in self.seasonal_adjustments:
            adjusted_duration += self.seasonal_adjustments[season]
        
        # Apply weather impacts if applicable
        if weather_conditions:
            max_impact = 1.0  # Start with no impact
            for condition in weather_conditions:
                if condition in self.weather_impact:
                    # Use the most severe weather impact
                    max_impact = max(max_impact, self.weather_impact[condition])
            
            # Apply the weather impact multiplier
            adjusted_duration = timedelta(seconds=adjusted_duration.total_seconds() * max_impact)
        
        return adjusted_duration
    
    def add_note(self, note: str) -> None:
        """Add a note to the route's record.
        
        Args:
            note: The note to add
        """
        self.notes = f"{datetime.now().isoformat()}: {note}\n{self.notes}"
        self.last_updated = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the route to a dictionary representation.
        
        Returns:
            Dictionary representation of the route
        """
        return {
            "route_id": self.route_id,
            "origin": self.origin,
            "destination": self.destination,
            "distance": self.distance,
            "typical_duration": self.typical_duration.total_seconds(),
            "airlines": self.airlines,
            "average_delay": self.average_delay.total_seconds(),
            "delay_history": [d.total_seconds() for d in self.delay_history],
            "seasonal_adjustments": {k: v.total_seconds() for k, v in self.seasonal_adjustments.items()},
            "weather_impact": self.weather_impact,
            "alternate_airports": self.alternate_airports,
            "waypoints": self.waypoints,
            "notes": self.notes,
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Route':
        """Create a Route instance from a dictionary.
        
        Args:
            data: Dictionary containing route data
            
        Returns:
            A new Route instance
        """
        route = cls(
            origin=data["origin"],
            destination=data["destination"],
            distance=data["distance"],
            typical_duration=timedelta(seconds=data["typical_duration"]),
            route_id=data["route_id"]
        )
        
        route.airlines = data.get("airlines", [])
        route.average_delay = timedelta(seconds=data.get("average_delay", 0))
        route.delay_history = [timedelta(seconds=d) for d in data.get("delay_history", [])]
        route.seasonal_adjustments = {k: timedelta(seconds=v) for k, v in data.get("seasonal_adjustments", {}).items()}
        route.weather_impact = data.get("weather_impact", {})
        route.alternate_airports = data.get("alternate_airports", {})
        route.waypoints = data.get("waypoints", [])
        route.notes = data.get("notes", "")
        route.last_updated = datetime.fromisoformat(data["last_updated"])
        
        return route
    
    def __str__(self) -> str:
        """Return a string representation of the route.
        
        Returns:
            String representation of the route
        """
        return f"Route: {self.origin} to {self.destination}, Distance: {self.distance} km, " \
               f"Duration: {self.typical_duration}"