from typing import Dict, List, Any, Optional, Callable, Union
from datetime import datetime, timedelta
import random

# Import system components that will provide real data
try:
    from ..security_checkpoint.security_checkpoint_manager import SecurityCheckpointManager
    from ..baggage_tracking.baggage_tracking_system import BaggageTrackingSystem
    from ..flight_management.flight_manager import FlightManager
    from ..resource_allocation.resource_manager import ResourceAllocationManager
    from ..passenger_interface.queue_management import QueueManagementSystem
    from ..staff_management.staff_manager import StaffManager
except ImportError:
    # For development/testing when components might not be available
    pass


class DashboardDataProvider:
    """Provider for dashboard data from various airport systems."""
    
    def __init__(self):
        """Initialize the dashboard data provider."""
        # System components
        self.security_manager = None
        self.baggage_system = None
        self.flight_manager = None
        self.resource_manager = None
        self.queue_system = None
        self.staff_manager = None
        self.security_analytics = None
        self.security_dashboard_integration = None
        
        # Cache for data that doesn't need to be fetched frequently
        self.data_cache = {}
        self.cache_timestamps = {}
        
        # Default cache expiration in seconds
        self.default_cache_expiration = 60
        
        # Data source mapping
        self.data_source_mapping = {
            'passenger_flow': self.get_passenger_flow_data,
            'queue_length': self.get_queue_length_data,
            'baggage_tracking': self.get_baggage_tracking_data,
            'flight_status': self.get_flight_status_data,
            'security_status': self.get_security_status_data,
            'resource_utilization': self.get_resource_utilization_data,
            'staff_availability': self.get_staff_availability_data,
            'airport_info': self.get_airport_info_data
        }
    
    def get_data(self, data_source: str, metric_name: str = None) -> Dict[str, Any]:
        """Get data for a specific data source.
        
        Args:
            data_source: Name of the data source
            metric_name: Optional metric name for the data source
            
        Returns:
            Data from the specified source
        """
        if data_source not in self.data_source_mapping:
            return {"error": f"Unknown data source: {data_source}"}
            
        try:
            return self.data_source_mapping[data_source](metric_name or data_source)
        except Exception as e:
            return {"error": f"Failed to get data: {str(e)}"}
    
    def get_airport_info_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get airport information data.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Airport information data
        """
        # Simulate airport info data
        airports = {
            'DEL': {
                'code': 'DEL',
                'name': 'Indira Gandhi International Airport',
                'city': 'Delhi',
                'country': 'India',
                'status': 'Operational',
                'runways': 3,
                'terminals': 3,
                'daily_flights': 1200,
                'annual_passengers': '67 million'
            },
            'BLR': {
                'code': 'BLR',
                'name': 'Kempegowda International Airport',
                'city': 'Bangalore',
                'country': 'India',
                'status': 'Operational',
                'runways': 2,
                'terminals': 1,
                'daily_flights': 800,
                'annual_passengers': '33 million'
            },
            'GOX': {
                'code': 'GOX',
                'name': 'Goa International Airport',
                'city': 'Goa',
                'country': 'India',
                'status': 'Operational',
                'runways': 1,
                'terminals': 1,
                'daily_flights': 150,
                'annual_passengers': '8 million'
            },
            'PNY': {
                'code': 'PNY',
                'name': 'Puducherry Airport',
                'city': 'Puducherry',
                'country': 'India',
                'status': 'Operational',
                'runways': 1,
                'terminals': 1,
                'daily_flights': 50,
                'annual_passengers': '2 million'
            },
            'IXJ': {
                'code': 'IXJ',
                'name': 'Jammu Airport',
                'city': 'Jammu',
                'country': 'India',
                'status': 'Operational',
                'runways': 1,
                'terminals': 1,
                'daily_flights': 80,
                'annual_passengers': '3 million'
            },
            'SXR': {
                'code': 'SXR',
                'name': 'Srinagar Airport',
                'city': 'Srinagar',
                'country': 'India',
                'status': 'Operational',
                'runways': 1,
                'terminals': 1,
                'daily_flights': 100,
                'annual_passengers': '4 million'
            }
        }
        
        return {
            'airports': airports,
            'total_airports': len(airports),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_baggage_tracking_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get baggage tracking data with conveyor belt information.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Baggage tracking data including conveyor belt status
        """
        # Simulate conveyor belt data
        conveyor_belts = {
            'check_in': {
                'id': 'CI-01',
                'status': 'operational',
                'speed': '0.5 m/s',
                'baggage_count': 45,
                'capacity': 100,
                'location': 'Terminal 1, Level 2'
            },
            'security': {
                'id': 'SEC-01',
                'status': 'operational',
                'speed': '0.3 m/s',
                'baggage_count': 23,
                'capacity': 50,
                'location': 'Security Checkpoint A'
            },
            'sorting': {
                'id': 'SORT-01',
                'status': 'operational',
                'speed': '0.8 m/s',
                'baggage_count': 67,
                'capacity': 200,
                'location': 'Baggage Sorting Center'
            },
            'arrivals': {
                'id': 'ARR-01',
                'status': 'operational',
                'speed': '0.4 m/s',
                'baggage_count': 34,
                'capacity': 80,
                'location': 'Arrivals Hall, Carousel 1'
            }
        }
        
        # Simulate baggage movement on conveyor belts
        baggage_movements = []
        for belt_id, belt_info in conveyor_belts.items():
            for i in range(min(belt_info['baggage_count'], 10)):  # Show up to 10 bags per belt
                baggage_movements.append({
                    'baggage_id': f'BAG-{belt_id}-{i+1:03d}',
                    'belt_id': belt_id,
                    'position': i * 0.1,  # Position on belt (0.0 to 1.0)
                    'status': 'moving',
                    'destination': 'arrivals' if belt_id == 'arrivals' else 'next_station',
                    'estimated_arrival': '2 minutes' if belt_id == 'arrivals' else '5 minutes'
                })
        
        return {
            'conveyor_belts': conveyor_belts,
            'baggage_movements': baggage_movements,
            'total_baggage': sum(belt['baggage_count'] for belt in conveyor_belts.values()),
            'total_belts': len(conveyor_belts),
            'operational_belts': len([belt for belt in conveyor_belts.values() if belt['status'] == 'operational']),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_flight_status_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get flight status data.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Flight status data
        """
        # Simulate flight data
        flights = [
            {
                'flight_number': 'AI-101',
                'origin': 'DEL',
                'destination': 'BLR',
                'status': 'Boarding',
                'departure_time': '10:30',
                'gate': 'A12',
                'terminal': 'T1'
            },
            {
                'flight_number': '6E-205',
                'origin': 'BLR',
                'destination': 'GOX',
                'status': 'Delayed',
                'departure_time': '11:15',
                'gate': 'B08',
                'terminal': 'T2'
            },
            {
                'flight_number': 'SG-301',
                'origin': 'GOX',
                'destination': 'DEL',
                'status': 'On Time',
                'departure_time': '12:00',
                'gate': 'C15',
                'terminal': 'T1'
            },
            {
                'flight_number': 'AI-401',
                'origin': 'DEL',
                'destination': 'IXJ',
                'status': 'Boarding',
                'departure_time': '13:45',
                'gate': 'A05',
                'terminal': 'T1'
            }
        ]
        
        return {
            'flights': flights,
            'total_flights': len(flights),
            'on_time': len([f for f in flights if f['status'] == 'On Time']),
            'delayed': len([f for f in flights if f['status'] == 'Delayed']),
            'boarding': len([f for f in flights if f['status'] == 'Boarding']),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_security_status_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get security checkpoint status data.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Security status data
        """
        # Simulate security checkpoint data
        checkpoints = {
            'A': {
                'status': 'operational',
                'queue_length': 15,
                'wait_time': '8 minutes',
                'staff_count': 4,
                'scanners': 2,
                'last_incident': 'None'
            },
            'B': {
                'status': 'operational',
                'queue_length': 8,
                'wait_time': '4 minutes',
                'staff_count': 3,
                'scanners': 1,
                'last_incident': 'None'
            },
            'C': {
                'status': 'maintenance',
                'queue_length': 0,
                'wait_time': 'N/A',
                'staff_count': 1,
                'scanners': 0,
                'last_incident': 'Scanner calibration'
            }
        }
        
        return {
            'checkpoints': checkpoints,
            'total_checkpoints': len(checkpoints),
            'operational': len([cp for cp in checkpoints.values() if cp['status'] == 'operational']),
            'total_queue_length': sum(cp['queue_length'] for cp in checkpoints.values()),
            'average_wait_time': '6 minutes',
            'timestamp': datetime.now().isoformat()
        }
    
    def get_resource_utilization_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get resource utilization data.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Resource utilization data
        """
        # Simulate resource utilization data
        resources = {
            'check_in_counters': {
                'total': 24,
                'in_use': 18,
                'utilization': 75.0
            },
            'security_scanners': {
                'total': 8,
                'in_use': 6,
                'utilization': 75.0
            },
            'baggage_carousels': {
                'total': 12,
                'in_use': 10,
                'utilization': 83.3
            },
            'parking_spaces': {
                'total': 500,
                'in_use': 320,
                'utilization': 64.0
            },
            'restaurants': {
                'total': 15,
                'in_use': 15,
                'utilization': 100.0
            }
        }
        
        return {
            'resources': resources,
            'overall_utilization': sum(r['utilization'] for r in resources.values()) / len(resources),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_staff_availability_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get staff availability data.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Staff availability data
        """
        # Simulate staff data
        staff = {
            'check_in': {
                'total': 45,
                'available': 38,
                'on_break': 5,
                'off_duty': 2
            },
            'security': {
                'total': 32,
                'available': 28,
                'on_break': 3,
                'off_duty': 1
            },
            'baggage_handling': {
                'total': 28,
                'available': 25,
                'on_break': 2,
                'off_duty': 1
            },
            'customer_service': {
                'total': 20,
                'available': 18,
                'on_break': 1,
                'off_duty': 1
            },
            'maintenance': {
                'total': 15,
                'available': 12,
                'on_break': 2,
                'off_duty': 1
            }
        }
        
        total_staff = sum(dept['total'] for dept in staff.values())
        available_staff = sum(dept['available'] for dept in staff.values())
        
        return {
            'departments': staff,
            'total_staff': total_staff,
            'available_staff': available_staff,
            'availability_percentage': (available_staff / total_staff) * 100 if total_staff > 0 else 0,
            'timestamp': datetime.now().isoformat()
        }
    
    def register_security_system(self, security_manager):
        """Register the security checkpoint manager.
        
        Args:
            security_manager: Security checkpoint manager
        """
        self.security_manager = security_manager
        
    def register_queue_system(self, queue_manager):
        """Register the queue management system.
        
        Args:
            queue_manager: Queue management system
        """
        self.queue_system = queue_manager
        
    def register_security_analytics(self, security_analytics):
        """Register the security analytics system.
        
        Args:
            security_analytics: Security analytics system
        """
        self.security_analytics = security_analytics
        
    def register_resource_system(self, resource_manager):
        """Register the resource allocation manager.
        
        Args:
            resource_manager: Resource allocation manager
        """
        self.resource_manager = resource_manager
        
    def register_security_dashboard_integration(self, integration):
        """Register the security dashboard integration.
        
        Args:
            integration: Security dashboard integration
        """
        self.security_dashboard_integration = integration
    
    def connect_systems(self,
                       security_manager: Optional[SecurityCheckpointManager] = None,
                       baggage_system: Optional[BaggageTrackingSystem] = None,
                       flight_manager: Optional[FlightManager] = None,
                       resource_manager: Optional[ResourceAllocationManager] = None,
                       queue_system: Optional[QueueManagementSystem] = None,
                       staff_manager: Optional[StaffManager] = None) -> None:
        """Connect to airport systems.
        
        Args:
            security_manager: Security checkpoint manager
            baggage_system: Baggage tracking system
            flight_manager: Flight management system
            resource_manager: Resource allocation manager
            queue_system: Queue management system
            staff_manager: Staff management system
        """
        self.security_manager = security_manager
        self.baggage_system = baggage_system
        self.flight_manager = flight_manager
        self.resource_manager = resource_manager
        self.queue_system = queue_system
        self.staff_manager = staff_manager
    
    def _get_cached_data(self, cache_key: str, max_age_seconds: int = None) -> Optional[Any]:
        """Get data from cache if available and not expired.
        
        Args:
            cache_key: Key for the cached data
            max_age_seconds: Maximum age of cached data in seconds
            
        Returns:
            Cached data if available and not expired, None otherwise
        """
        if max_age_seconds is None:
            max_age_seconds = self.default_cache_expiration
            
        if cache_key in self.data_cache and cache_key in self.cache_timestamps:
            timestamp = self.cache_timestamps[cache_key]
            age = (datetime.now() - timestamp).total_seconds()
            
            if age <= max_age_seconds:
                return self.data_cache[cache_key]
        
        return None
    
    def _cache_data(self, cache_key: str, data: Any) -> None:
        """Cache data with current timestamp.
        
        Args:
            cache_key: Key for the cached data
            data: Data to cache
        """
        self.data_cache[cache_key] = data
        self.cache_timestamps[cache_key] = datetime.now()
    
    def get_passenger_flow_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get passenger flow data.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Passenger flow data
        """
        # Simulate passenger flow data with realistic patterns
        current_hour = datetime.now().hour
        
        # Generate 24 hours of data with realistic patterns
        passenger_flow = []
        for hour in range(24):
            # Base passenger count varies by time of day
            if 6 <= hour <= 9:  # Morning rush
                base_count = 120
                variation = 40
            elif 17 <= hour <= 20:  # Evening rush
                base_count = 150
                variation = 50
            elif 22 <= hour or hour <= 5:  # Late night
                base_count = 30
                variation = 20
            else:  # Regular hours
                base_count = 80
                variation = 30
            
            # Add some randomness and time-based patterns
            count = base_count + random.randint(-variation, variation)
            count = max(10, count)  # Ensure minimum count
            
            # Add special events (like holidays, weekends)
            if random.random() < 0.1:  # 10% chance of special event
                count = int(count * 1.5)
            
            passenger_flow.append({
                'time': f"{hour:02d}:00",
                'count': count,
                'trend': 'up' if count > base_count else 'down' if count < base_count else 'stable'
            })
        
        return {
            'passenger_flow': passenger_flow,
            'total_passengers': sum(p['count'] for p in passenger_flow),
            'peak_hour': max(passenger_flow, key=lambda x: x['count'])['time'],
            'peak_count': max(p['count'] for p in passenger_flow),
            'average_count': sum(p['count'] for p in passenger_flow) // 24
        }
    
    def get_queue_length_data(self, metric_name: str = None) -> Dict[str, Any]:
        """Get queue length data.
        
        Args:
            metric_name: Optional metric name
            
        Returns:
            Queue length data
        """
        # Simulate queue length data for different checkpoints
        checkpoints = [
            {'id': 'SEC-A', 'name': 'Security Checkpoint A', 'location': 'Terminal 1', 'type': 'Security'},
            {'id': 'SEC-B', 'name': 'Security Checkpoint B', 'location': 'Terminal 1', 'type': 'Security'},
            {'id': 'SEC-C', 'name': 'Security Checkpoint C', 'location': 'Terminal 2', 'type': 'Security'},
            {'id': 'CHK-IN', 'name': 'Check-in Counter', 'location': 'Ground Floor', 'type': 'Check-in'},
            {'id': 'IMM-A', 'name': 'Immigration A', 'location': 'International', 'type': 'Immigration'},
            {'id': 'IMM-B', 'name': 'Immigration B', 'location': 'International', 'type': 'Immigration'}
        ]
        
        queue_data = []
        for checkpoint in checkpoints:
            # Generate realistic queue lengths based on checkpoint type and time
            if checkpoint['type'] == 'Security':
                base_length = random.randint(15, 35)
                variation = 10
            elif checkpoint['type'] == 'Check-in':
                base_length = random.randint(8, 20)
                variation = 8
            else:  # Immigration
                base_length = random.randint(5, 15)
                variation = 5
            
            # Add time-based variations
            current_hour = datetime.now().hour
            if 6 <= current_hour <= 9 or 17 <= current_hour <= 20:  # Rush hours
                base_length = int(base_length * 1.5)
            
            queue_length = max(0, base_length + random.randint(-variation, variation))
            
            # Calculate wait time (roughly 2-3 minutes per person)
            wait_time = queue_length * random.uniform(1.5, 3.0)
            
            queue_data.append({
                'checkpoint': checkpoint['name'],
                'id': checkpoint['id'],
                'location': checkpoint['location'],
                'type': checkpoint['type'],
                'length': queue_length,
                'wait_time': round(wait_time, 1),
                'status': 'Operational' if random.random() > 0.05 else 'Maintenance',
                'capacity': base_length + variation * 2
            })
        
        return {
            'queue_length': queue_data,
            'total_queues': len(queue_data),
            'average_wait_time': round(sum(q['wait_time'] for q in queue_data) / len(queue_data), 1),
            'longest_queue': max(queue_data, key=lambda x: x['length']),
            'shortest_queue': min(queue_data, key=lambda x: x['length'])
        }
    
    def get_flight_data(self) -> Dict[str, Any]:
        """Get flight data.
        
        Returns:
            Flight data
        """
        cache_key = "flight_data"
        cached_data = self._get_cached_data(cache_key, 60)  # 1 minute cache
        
        if cached_data:
            return cached_data
        
        # Try to get real data if systems are connected
        if self.flight_manager:
            try:
                now = datetime.now()
                flights = self.flight_manager.get_upcoming_departures(
                    start_time=now,
                    end_time=now + timedelta(hours=3),
                    limit=10
                )
                
                rows = []
                for flight in flights:
                    rows.append({
                        "id": flight.id,
                        "flight_number": flight.flight_number,
                        "airline": flight.airline,
                        "destination": f"{flight.destination_city} ({flight.destination_code})",
                        "scheduled_time": flight.scheduled_departure.strftime("%H:%M"),
                        "estimated_time": flight.estimated_departure.strftime("%H:%M"),
                        "status": flight.status,
                        "gate": flight.gate
                    })
                
                data = {"rows": rows}
                self._cache_data(cache_key, data)
                return data
            except Exception as e:
                print(f"Error getting flight data: {e}")
        
        # Fall back to sample data
        now = datetime.now()
        
        # Sample airlines and destinations
        airlines = [
            "American Airlines", "Delta Airlines", "United Airlines", 
            "Southwest Airlines", "JetBlue", "British Airways", "Lufthansa"
        ]
        
        destinations = [
            {"city": "New York", "code": "JFK"},
            {"city": "Atlanta", "code": "ATL"},
            {"city": "Chicago", "code": "ORD"},
            {"city": "Denver", "code": "DEN"},
            {"city": "Boston", "code": "BOS"},
            {"city": "Los Angeles", "code": "LAX"},
            {"city": "San Francisco", "code": "SFO"},
            {"city": "Dallas", "code": "DFW"},
            {"city": "Miami", "code": "MIA"},
            {"city": "London", "code": "LHR"}
        ]
        
        statuses = ["On Time", "Boarding", "Delayed", "Final Call", "Gate Closed"]
        
        # Generate random flights
        rows = []
        for i in range(8):
            airline = random.choice(airlines)
            destination = random.choice(destinations)
            status = random.choice(statuses)
            
            # Generate flight number
            airline_code = ''.join([word[0] for word in airline.split() if word[0].isupper()])
            if not airline_code:
                airline_code = airline[:2].upper()
            flight_number = f"{airline_code}{random.randint(100, 999)}"
            
            # Generate times
            scheduled_time = now + timedelta(minutes=(i+1)*20)
            
            # Add delay for some flights
            delay = 0
            if status == "Delayed":
                delay = random.randint(10, 45)
            
            estimated_time = scheduled_time + timedelta(minutes=delay)
            
            # Generate gate
            terminal = random.choice(["A", "B", "C", "D"])
            gate_number = random.randint(1, 25)
            gate = f"{terminal}{gate_number}"
            
            rows.append({
                "id": i + 1,
                "flight_number": flight_number,
                "airline": airline,
                "destination": f"{destination['city']} ({destination['code']})",
                "scheduled_time": scheduled_time.strftime("%H:%M"),
                "estimated_time": estimated_time.strftime("%H:%M"),
                "status": status,
                "gate": gate
            })
        
        data = {"rows": rows}
        self._cache_data(cache_key, data)
        return data
    
    def get_security_checkpoint_data(self, metric_name: str) -> Dict[str, Any]:
        """Get security checkpoint data.
        
        Args:
            metric_name: Name of the metric
            
        Returns:
            Data for the metric
        """
        cache_key = f"security_{metric_name}"
        cached_data = self._get_cached_data(cache_key, 60)  # 1 minute cache
        
        if cached_data:
            return cached_data
        
        # Try to get real data if systems are connected
        if self.security_manager:
            try:
                if metric_name == "open_security_lanes":
                    lanes = self.security_manager.get_lanes_by_status("open")
                    current = len(lanes)
                    
                    # Get previous value from 15 minutes ago
                    previous_stats = self.security_manager.get_historical_statistics(time_offset=-15)
                    previous = previous_stats.get("open_lanes", current - 1)
                    
                    data = {"value": current, "previous_value": previous}
                    self._cache_data(cache_key, data)
                    return data
                elif metric_name == "security_throughput":
                    current = self.security_manager.get_current_throughput()
                    previous = self.security_manager.get_historical_throughput(time_offset=-60)
                    
                    data = {"value": current, "previous_value": previous}
                    self._cache_data(cache_key, data)
                    return data
                elif metric_name == "security_staffing":
                    required = self.security_manager.get_required_staff_count()
                    actual = len(self.security_manager.get_officers_by_status("on_duty"))
                    
                    current = (actual / required * 100) if required > 0 else 0
                    
                    # Get previous value from yesterday
                    previous_stats = self.security_manager.get_historical_statistics(time_offset=-1440)
                    previous_required = previous_stats.get("required_staff", required)
                    previous_actual = previous_stats.get("actual_staff", actual - 1)
                    previous = (previous_actual / previous_required * 100) if previous_required > 0 else 0
                    
                    data = {"value": round(current, 0), "previous_value": round(previous, 0)}
                    self._cache_data(cache_key, data)
                    return data
                elif metric_name == "security_alarm_rate":
                    current = self.security_manager.get_alarm_rate() * 100  # Convert to percentage
                    previous = self.security_manager.get_historical_alarm_rate(time_offset=-1440) * 100
                    
                    data = {"value": round(current, 1), "previous_value": round(previous, 1)}
                    self._cache_data(cache_key, data)
                    return data
            except Exception as e:
                print(f"Error getting security checkpoint data: {e}")
        
        # Fall back to sample data
        hour = datetime.now().hour
        if metric_name == "open_security_lanes":
            # More lanes open during busy hours
            base_value = 4
            if 5 <= hour <= 9:  # Morning rush
                base_value = 8
            elif 16 <= hour <= 19:  # Evening rush
                base_value = 7
            
            # Add some randomness
            current = max(1, base_value + random.randint(-1, 1))
            previous = max(1, current + random.randint(-2, 1))
            
            data = {"value": current, "previous_value": previous}
            self._cache_data(cache_key, data)
            return data
        elif metric_name == "security_throughput":
            # Calculate based on open lanes
            lanes_data = self.get_security_checkpoint_data("open_security_lanes")
            lanes = lanes_data["value"]
            
            # Each lane processes 80-120 passengers per hour
            lane_throughput = random.randint(80, 120)
            current = lanes * lane_throughput
            
            previous_lanes = lanes_data["previous_value"]
            previous_lane_throughput = random.randint(80, 120)
            previous = previous_lanes * previous_lane_throughput
            
            data = {"value": current, "previous_value": previous}
            self._cache_data(cache_key, data)
            return data
        elif metric_name == "security_staffing":
            # Staffing levels
            base_value = 85
            
            # Add some randomness
            current = min(100, max(50, base_value + random.randint(-10, 5)))
            previous = min(100, max(50, current + random.randint(-5, 5)))
            
            data = {"value": current, "previous_value": previous}
            self._cache_data(cache_key, data)
            return data
        elif metric_name == "security_alarm_rate":
            # Alarm rate (percentage)
            base_value = 4.5
            
            # Add some randomness
            current = max(0.5, min(10.0, base_value + random.uniform(-1.0, 1.0)))
            previous = max(0.5, min(10.0, current + random.uniform(-0.5, 0.5)))
            
            data = {"value": round(current, 1), "previous_value": round(previous, 1)}
            self._cache_data(cache_key, data)
            return data
        
        return {"value": 0, "previous_value": 0}
    
    def get_baggage_handling_data(self, metric_name: str) -> Dict[str, Any]:
        """Get baggage handling data.
        
        Args:
            metric_name: Name of the metric
            
        Returns:
            Data for the metric
        """
        cache_key = f"baggage_{metric_name}"
        cached_data = self._get_cached_data(cache_key, 60)  # 1 minute cache
        
        if cached_data:
            return cached_data
        
        # Try to get real data if systems are connected
        if self.baggage_system:
            try:
                if metric_name == "baggage_throughput":
                    current = self.baggage_system.get_current_throughput()
                    previous = self.baggage_system.get_historical_throughput(time_offset=-60)
                    
                    data = {"value": current, "previous_value": previous}
                    self._cache_data(cache_key, data)
                    return data
                elif metric_name == "mishandled_bags":
                    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
                    current = self.baggage_system.get_mishandled_bags_count(start_time=today)
                    
                    yesterday = today - timedelta(days=1)
                    previous = self.baggage_system.get_mishandled_bags_count(
                        start_time=yesterday, end_time=today
                    )
                    
                    data = {"value": current, "previous_value": previous}
                    self._cache_data(cache_key, data)
                    return data
                elif metric_name == "bag_delivery_time":
                    current = self.baggage_system.get_average_delivery_time()
                    previous = self.baggage_system.get_historical_average_delivery_time(time_offset=-1440)
                    
                    data = {"value": current, "previous_value": previous}
                    self._cache_data(cache_key, data)
                    return data
                elif metric_name == "baggage_system_uptime":
                    current = self.baggage_system.get_system_uptime() * 100  # Convert to percentage
                    previous = self.baggage_system.get_historical_uptime(time_offset=-1440) * 100
                    
                    data = {"value": current, "previous_value": previous}
                    self._cache_data(cache_key, data)
                    return data
            except Exception as e:
                print(f"Error getting baggage handling data: {e}")
        
        # Fall back to sample data
        hour = datetime.now().hour
        if metric_name == "baggage_throughput":
            # More baggage during busy hours
            base_value = 600
            if 5 <= hour <= 9:  # Morning rush
                base_value = 1200
            elif 16 <= hour <= 19:  # Evening rush
                base_value = 1000
            
            # Add some randomness
            current = base_value + random.randint(-100, 100)
            previous = current + random.randint(-80, 80)
            
            data = {"value": current, "previous_value": previous}
            self._cache_data(cache_key, data)
            return data
        elif metric_name == "mishandled_bags":
            # Mishandled bags (daily count)
            base_value = 12
            
            # Add some randomness
            current = max(0, base_value + random.randint(-5, 8))
            previous = max(0, base_value + random.randint(-4, 10))
            
            data = {"value": current, "previous_value": previous}
            self._cache_data(cache_key, data)
            return data
        elif metric_name == "bag_delivery_time":
            # Delivery time in minutes
            base_value = 18.0
            
            # Add some randomness
            current = max(5.0, base_value + random.uniform(-3.0, 3.0))
            previous = max(5.0, base_value + random.uniform(-2.5, 2.5))
            
            data = {"value": round(current, 1), "previous_value": round(previous, 1)}
            self._cache_data(cache_key, data)
            return data
        elif metric_name == "baggage_system_uptime":
            # System uptime percentage (should be high)
            base_value = 99.85
            
            # Add small randomness
            current = min(100.0, max(98.0, base_value + random.uniform(-0.2, 0.1)))
            previous = min(100.0, max(98.0, base_value + random.uniform(-0.15, 0.15)))
            
            data = {"value": round(current, 2), "previous_value": round(previous, 2)}
            self._cache_data(cache_key, data)
            return data
        
        return {"value": 0, "previous_value": 0}
    
    def get_available_data_sources(self) -> List[Dict[str, Any]]:
        """Get a list of available data sources for dashboards.
        
        Returns:
            List of data source objects with id, name, and description
        """
        # Return a list of available data sources
        return [
            {
                "id": "passenger_flow",
                "name": "Passenger Flow",
                "description": "Data related to passenger movement through the airport"
            },
            {
                "id": "queue_length",
                "name": "Queue Management",
                "description": "Data related to queue lengths and wait times"
            },
            {
                "id": "security_checkpoint",
                "name": "Security Checkpoint",
                "description": "Data related to security checkpoint operations"
            },
            {
                "id": "baggage_handling",
                "name": "Baggage Handling",
                "description": "Data related to baggage processing and delivery"
            },
            {
                "id": "flight_data",
                "name": "Flight Information",
                "description": "Data related to flight schedules and status"
            },
            {
                "id": "resource_utilization",
                "name": "Resource Utilization",
                "description": "Data related to airport resource usage"
            }
        ]
    
    def get_resource_utilization_data(self) -> Dict[str, Any]:
        """Get resource utilization data.
        
        Returns:
            Resource utilization data
        """
        cache_key = "resource_utilization"
        cached_data = self._get_cached_data(cache_key, 300)  # 5 minute cache
        
        if cached_data:
            return cached_data
        
        # Try to get real data if systems are connected
        if self.resource_manager:
            try:
                # Get utilization for different resource types
                gates_util = self.resource_manager.get_resource_utilization_by_type("gate")
                checkin_util = self.resource_manager.get_resource_utilization_by_type("check_in_counter")
                security_util = self.resource_manager.get_resource_utilization_by_type("security_lane")
                baggage_util = self.resource_manager.get_resource_utilization_by_type("baggage_carousel")
                staff_util = self.resource_manager.get_resource_utilization_by_type("staff")
                vehicle_util = self.resource_manager.get_resource_utilization_by_type("vehicle")
                
                data = {
                    "categories": ["Gates", "Check-in", "Security", "Baggage", "Staff", "Vehicles"],
                    "series": [
                        {
                            "name": "Current Utilization",
                            "data": [
                                round(gates_util * 100),
                                round(checkin_util * 100),
                                round(security_util * 100),
                                round(baggage_util * 100),
                                round(staff_util * 100),
                                round(vehicle_util * 100)
                            ]
                        }
                    ]
                }
                self._cache_data(cache_key, data)
                return data
            except Exception as e:
                print(f"Error getting resource utilization data: {e}")
        
        # Fall back to sample data
        hour = datetime.now().hour
        
        # Base utilization varies by time of day
        base_util = 50
        if 5 <= hour <= 9:  # Morning rush
            base_util = 80
        elif 16 <= hour <= 19:  # Evening rush
            base_util = 75
        elif 22 <= hour or hour <= 4:  # Night
            base_util = 30
        
        # Generate utilization for each resource type
        gates_util = min(100, max(20, base_util + random.randint(-5, 15)))
        checkin_util = min(100, max(20, base_util + random.randint(-15, 5)))
        security_util = min(100, max(20, base_util + random.randint(0, 20)))
        baggage_util = min(100, max(20, base_util + random.randint(-10, 10)))
        staff_util = min(100, max(20, base_util + random.randint(-5, 10)))
        vehicle_util = min(100, max(20, base_util + random.randint(-20, 0)))
        
        data = {
            "categories": ["Gates", "Check-in", "Security", "Baggage", "Staff", "Vehicles"],
            "series": [
                {
                    "name": "Current Utilization",
                    "data": [gates_util, checkin_util, security_util, baggage_util, staff_util, vehicle_util]
                }
            ]
        }
        self._cache_data(cache_key, data)
        return data