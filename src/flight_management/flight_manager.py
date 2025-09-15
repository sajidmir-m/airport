import json
import os
from typing import Dict, Any, List, Optional, Tuple, Set
from datetime import datetime, timedelta
import uuid

from .flight import Flight, FlightStatus
from .aircraft import Aircraft, AircraftType
from .airline import Airline
from .gate import Gate, GateStatus
from .route import Route
from .schedule import Schedule, ScheduleEntry, ScheduleFrequency


class FlightManager:
    """Main class for managing flights and related entities in the airport system."""
    
    def __init__(self, data_dir: Optional[str] = None):
        """Initialize the flight manager.
        
        Args:
            data_dir: Directory for storing flight data (defaults to current directory)
        """
        self.data_dir = data_dir or os.path.join(os.getcwd(), "data", "flight_management")
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Initialize data stores
        self.flights: Dict[str, Flight] = {}
        self.aircraft: Dict[str, Aircraft] = {}
        self.airlines: Dict[str, Airline] = {}
        self.gates: Dict[str, Gate] = {}
        self.routes: Dict[str, Route] = {}
        self.schedule = Schedule()
        
        # Load data if available
        self.load_data()
    
    def load_data(self) -> None:
        """Load flight management data from files."""
        try:
            # Load flights
            flights_file = os.path.join(self.data_dir, "flights.json")
            if os.path.exists(flights_file):
                with open(flights_file, 'r') as f:
                    flights_data = json.load(f)
                    for flight_id, flight_data in flights_data.items():
                        self.flights[flight_id] = Flight.from_dict(flight_data)
            
            # Load aircraft
            aircraft_file = os.path.join(self.data_dir, "aircraft.json")
            if os.path.exists(aircraft_file):
                with open(aircraft_file, 'r') as f:
                    aircraft_data = json.load(f)
                    for aircraft_id, aircraft_info in aircraft_data.items():
                        self.aircraft[aircraft_id] = Aircraft.from_dict(aircraft_info)
            
            # Load airlines
            airlines_file = os.path.join(self.data_dir, "airlines.json")
            if os.path.exists(airlines_file):
                with open(airlines_file, 'r') as f:
                    airlines_data = json.load(f)
                    for airline_id, airline_info in airlines_data.items():
                        self.airlines[airline_id] = Airline.from_dict(airline_info)
            
            # Load gates
            gates_file = os.path.join(self.data_dir, "gates.json")
            if os.path.exists(gates_file):
                with open(gates_file, 'r') as f:
                    gates_data = json.load(f)
                    for gate_id, gate_info in gates_data.items():
                        self.gates[gate_id] = Gate.from_dict(gate_info)
            
            # Load routes
            routes_file = os.path.join(self.data_dir, "routes.json")
            if os.path.exists(routes_file):
                with open(routes_file, 'r') as f:
                    routes_data = json.load(f)
                    for route_id, route_info in routes_data.items():
                        self.routes[route_id] = Route.from_dict(route_info)
            
            # Load schedule
            schedule_file = os.path.join(self.data_dir, "schedule.json")
            if os.path.exists(schedule_file):
                with open(schedule_file, 'r') as f:
                    schedule_data = json.load(f)
                    self.schedule = Schedule.from_dict(schedule_data)
        
        except Exception as e:
            print(f"Error loading flight management data: {e}")
    
    def save_data(self) -> None:
        """Save flight management data to files."""
        try:
            # Save flights
            flights_data = {flight_id: flight.to_dict() for flight_id, flight in self.flights.items()}
            with open(os.path.join(self.data_dir, "flights.json"), 'w') as f:
                json.dump(flights_data, f, indent=2)
            
            # Save aircraft
            aircraft_data = {aircraft_id: aircraft.to_dict() for aircraft_id, aircraft in self.aircraft.items()}
            with open(os.path.join(self.data_dir, "aircraft.json"), 'w') as f:
                json.dump(aircraft_data, f, indent=2)
            
            # Save airlines
            airlines_data = {airline_id: airline.to_dict() for airline_id, airline in self.airlines.items()}
            with open(os.path.join(self.data_dir, "airlines.json"), 'w') as f:
                json.dump(airlines_data, f, indent=2)
            
            # Save gates
            gates_data = {gate_id: gate.to_dict() for gate_id, gate in self.gates.items()}
            with open(os.path.join(self.data_dir, "gates.json"), 'w') as f:
                json.dump(gates_data, f, indent=2)
            
            # Save routes
            routes_data = {route_id: route.to_dict() for route_id, route in self.routes.items()}
            with open(os.path.join(self.data_dir, "routes.json"), 'w') as f:
                json.dump(routes_data, f, indent=2)
            
            # Save schedule
            with open(os.path.join(self.data_dir, "schedule.json"), 'w') as f:
                json.dump(self.schedule.to_dict(), f, indent=2)
        
        except Exception as e:
            print(f"Error saving flight management data: {e}")
    
    # Flight management methods
    
    def create_flight(self, 
                      flight_number: str,
                      airline_code: str,
                      origin: str,
                      destination: str,
                      scheduled_departure: datetime,
                      scheduled_arrival: datetime,
                      aircraft_id: Optional[str] = None,
                      gate: Optional[str] = None) -> Flight:
        """Create a new flight.
        
        Args:
            flight_number: The flight number
            airline_code: The airline code
            origin: The origin airport code
            destination: The destination airport code
            scheduled_departure: The scheduled departure time
            scheduled_arrival: The scheduled arrival time
            aircraft_id: The ID of the aircraft assigned to this flight
            gate: The gate assigned to this flight
            
        Returns:
            The newly created Flight object
        """
        # Validate airline exists
        airline_exists = False
        for airline in self.airlines.values():
            if airline.code == airline_code:
                airline_exists = True
                break
        
        if not airline_exists:
            raise ValueError(f"Airline with code {airline_code} does not exist")
        
        # Validate aircraft if provided
        if aircraft_id and aircraft_id not in self.aircraft:
            raise ValueError(f"Aircraft with ID {aircraft_id} does not exist")
        
        # Validate gate if provided
        if gate and not any(g.gate_number == gate for g in self.gates.values()):
            raise ValueError(f"Gate {gate} does not exist")
        
        # Create the flight
        flight = Flight(
            flight_number=flight_number,
            airline_code=airline_code,
            origin=origin,
            destination=destination,
            scheduled_departure=scheduled_departure,
            scheduled_arrival=scheduled_arrival,
            aircraft_id=aircraft_id,
            gate=gate
        )
        
        self.flights[flight.flight_id] = flight
        
        # Update airline's active flights
        for airline in self.airlines.values():
            if airline.code == airline_code:
                airline.add_active_flight(flight.flight_id)
                break
        
        return flight
    
    def get_flight(self, flight_id: str) -> Optional[Flight]:
        """Get a flight by ID.
        
        Args:
            flight_id: The ID of the flight to get
            
        Returns:
            The Flight object, or None if not found
        """
        return self.flights.get(flight_id)
    
    def get_flight_by_number(self, airline_code: str, flight_number: str, 
                            departure_date: Optional[datetime] = None) -> Optional[Flight]:
        """Get a flight by airline code and flight number.
        
        Args:
            airline_code: The airline code
            flight_number: The flight number
            departure_date: Optional departure date to narrow down the search
            
        Returns:
            The Flight object, or None if not found
        """
        full_flight_number = f"{airline_code}{flight_number}"
        
        matching_flights = []
        for flight in self.flights.values():
            if flight.full_flight_number == full_flight_number:
                if departure_date is None or (
                    flight.scheduled_departure.date() == departure_date.date()):
                    matching_flights.append(flight)
        
        # If multiple matches, return the one closest to the current time
        if matching_flights:
            if len(matching_flights) == 1:
                return matching_flights[0]
            else:
                now = datetime.now()
                return min(matching_flights, 
                           key=lambda f: abs((f.scheduled_departure - now).total_seconds()))
        
        return None
    
    def update_flight_status(self, flight_id: str, new_status: FlightStatus, 
                            remarks: Optional[str] = None) -> Optional[Flight]:
        """Update the status of a flight.
        
        Args:
            flight_id: The ID of the flight to update
            new_status: The new status
            remarks: Optional remarks about the status change
            
        Returns:
            The updated Flight object, or None if not found
        """
        flight = self.get_flight(flight_id)
        if flight:
            flight.update_status(new_status, remarks)
            
            # Handle aircraft status updates based on flight status
            if flight.aircraft_id and flight.aircraft_id in self.aircraft:
                aircraft = self.aircraft[flight.aircraft_id]
                
                if new_status == FlightStatus.DEPARTED:
                    aircraft.set_status("IN_FLIGHT")
                elif new_status == FlightStatus.ARRIVED or new_status == FlightStatus.AT_GATE:
                    aircraft.set_status("AVAILABLE")
            
            # Handle gate status updates based on flight status
            if flight.gate:
                for gate in self.gates.values():
                    if gate.gate_number == flight.gate:
                        if new_status == FlightStatus.BOARDING or new_status == FlightStatus.AT_GATE:
                            if flight.aircraft_id:
                                gate.occupy(flight.aircraft_id)
                        elif new_status == FlightStatus.DEPARTED:
                            gate.vacate()
                        break
            
            return flight
        return None
    
    def delay_flight(self, flight_id: str, new_departure: datetime, reason: str) -> Optional[Flight]:
        """Delay a flight.
        
        Args:
            flight_id: The ID of the flight to delay
            new_departure: The new departure time
            reason: The reason for the delay
            
        Returns:
            The updated Flight object, or None if not found
        """
        flight = self.get_flight(flight_id)
        if flight:
            flight.delay(new_departure, reason)
            return flight
        return None
    
    def cancel_flight(self, flight_id: str, reason: str) -> Optional[Flight]:
        """Cancel a flight.
        
        Args:
            flight_id: The ID of the flight to cancel
            reason: The reason for cancellation
            
        Returns:
            The updated Flight object, or None if not found
        """
        flight = self.get_flight(flight_id)
        if flight:
            flight.cancel(reason)
            
            # Update aircraft status
            if flight.aircraft_id and flight.aircraft_id in self.aircraft:
                aircraft = self.aircraft[flight.aircraft_id]
                aircraft.unassign_from_flight()
            
            # Update gate status
            if flight.gate:
                for gate in self.gates.values():
                    if gate.gate_number == flight.gate:
                        gate.unassign_flight()
                        break
            
            # Update airline's active flights
            for airline in self.airlines.values():
                if airline.code == flight.airline_code:
                    airline.remove_active_flight(flight.flight_id)
                    break
            
            return flight
        return None
    
    def assign_aircraft_to_flight(self, flight_id: str, aircraft_id: str) -> Optional[Flight]:
        """Assign an aircraft to a flight.
        
        Args:
            flight_id: The ID of the flight
            aircraft_id: The ID of the aircraft
            
        Returns:
            The updated Flight object, or None if not found
        """
        flight = self.get_flight(flight_id)
        aircraft = self.aircraft.get(aircraft_id)
        
        if not flight:
            raise ValueError(f"Flight with ID {flight_id} does not exist")
        
        if not aircraft:
            raise ValueError(f"Aircraft with ID {aircraft_id} does not exist")
        
        # Check if aircraft is available
        if aircraft.status not in ["AVAILABLE", "ASSIGNED"]:
            raise ValueError(f"Aircraft {aircraft_id} is not available (status: {aircraft.status})")
        
        # Unassign from previous flight if any
        if aircraft.assigned_flight and aircraft.assigned_flight != flight_id:
            prev_flight = self.get_flight(aircraft.assigned_flight)
            if prev_flight:
                prev_flight.aircraft_id = None
        
        # Unassign previous aircraft if any
        if flight.aircraft_id and flight.aircraft_id != aircraft_id:
            prev_aircraft = self.aircraft.get(flight.aircraft_id)
            if prev_aircraft:
                prev_aircraft.unassign_from_flight()
        
        # Make the assignment
        flight.assign_aircraft(aircraft_id)
        aircraft.assign_to_flight(flight_id)
        
        return flight
    
    def assign_gate_to_flight(self, flight_id: str, gate_number: str) -> Optional[Flight]:
        """Assign a gate to a flight.
        
        Args:
            flight_id: The ID of the flight
            gate_number: The gate number
            
        Returns:
            The updated Flight object, or None if not found
        """
        flight = self.get_flight(flight_id)
        if not flight:
            raise ValueError(f"Flight with ID {flight_id} does not exist")
        
        # Find the gate
        gate = None
        for g in self.gates.values():
            if g.gate_number == gate_number:
                gate = g
                break
        
        if not gate:
            raise ValueError(f"Gate {gate_number} does not exist")
        
        # Check if gate is available
        if gate.status not in [GateStatus.AVAILABLE, GateStatus.RESERVED]:
            raise ValueError(f"Gate {gate_number} is not available (status: {gate.status.name})")
        
        # Calculate reservation times
        buffer_before = timedelta(minutes=30)  # Buffer time before departure
        buffer_after = timedelta(minutes=30)   # Buffer time after arrival
        
        reservation_start = flight.scheduled_departure - buffer_before
        reservation_end = flight.scheduled_arrival + buffer_after
        
        # Check if gate is available during the required time
        if not gate.is_available_during(reservation_start, reservation_end):
            raise ValueError(f"Gate {gate_number} is not available during the required time")
        
        # Make the assignment
        flight.assign_gate(gate_number)
        gate.assign_flight(flight.flight_id, reservation_start, reservation_end)
        
        return flight
    
    def get_flights_by_status(self, status: FlightStatus) -> List[Flight]:
        """Get all flights with a specific status.
        
        Args:
            status: The status to filter by
            
        Returns:
            List of Flight objects with the specified status
        """
        return [flight for flight in self.flights.values() if flight.status == status]
    
    def get_flights_by_airline(self, airline_code: str) -> List[Flight]:
        """Get all flights for a specific airline.
        
        Args:
            airline_code: The airline code to filter by
            
        Returns:
            List of Flight objects for the specified airline
        """
        return [flight for flight in self.flights.values() if flight.airline_code == airline_code]
    
    def get_flights_by_route(self, origin: str, destination: str) -> List[Flight]:
        """Get all flights for a specific route.
        
        Args:
            origin: The origin airport code
            destination: The destination airport code
            
        Returns:
            List of Flight objects for the specified route
        """
        return [flight for flight in self.flights.values() 
                if flight.origin == origin and flight.destination == destination]
    
    def get_flights_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Flight]:
        """Get all flights within a date range.
        
        Args:
            start_date: The start date
            end_date: The end date
            
        Returns:
            List of Flight objects within the date range
        """
        return [flight for flight in self.flights.values() 
                if start_date <= flight.scheduled_departure <= end_date]
    
    def get_departures(self, airport_code: str, date: Optional[datetime] = None) -> List[Flight]:
        """Get all departures from a specific airport.
        
        Args:
            airport_code: The airport code
            date: Optional date to filter by
            
        Returns:
            List of Flight objects departing from the specified airport
        """
        flights = [flight for flight in self.flights.values() if flight.origin == airport_code]
        
        if date:
            flights = [flight for flight in flights 
                      if flight.scheduled_departure.date() == date.date()]
        
        return sorted(flights, key=lambda f: f.scheduled_departure)
    
    def get_arrivals(self, airport_code: str, date: Optional[datetime] = None) -> List[Flight]:
        """Get all arrivals to a specific airport.
        
        Args:
            airport_code: The airport code
            date: Optional date to filter by
            
        Returns:
            List of Flight objects arriving at the specified airport
        """
        flights = [flight for flight in self.flights.values() if flight.destination == airport_code]
        
        if date:
            flights = [flight for flight in flights 
                      if flight.scheduled_arrival.date() == date.date()]
        
        return sorted(flights, key=lambda f: f.scheduled_arrival)
    
    # Aircraft management methods
    
    def register_aircraft(self, 
                         registration: str,
                         model: str,
                         airline_code: str,
                         aircraft_type: AircraftType,
                         capacity: int,
                         manufacturing_date: Optional[datetime] = None) -> Aircraft:
        """Register a new aircraft.
        
        Args:
            registration: The aircraft registration number
            model: The aircraft model
            airline_code: The airline code that owns this aircraft
            aircraft_type: The type of aircraft
            capacity: The passenger capacity
            manufacturing_date: The date the aircraft was manufactured
            
        Returns:
            The newly created Aircraft object
        """
        # Validate airline exists
        airline_exists = False
        for airline in self.airlines.values():
            if airline.code == airline_code:
                airline_exists = True
                break
        
        if not airline_exists:
            raise ValueError(f"Airline with code {airline_code} does not exist")
        
        # Check for duplicate registration
        for aircraft in self.aircraft.values():
            if aircraft.registration == registration:
                raise ValueError(f"Aircraft with registration {registration} already exists")
        
        # Create the aircraft
        aircraft = Aircraft(
            registration=registration,
            model=model,
            airline_code=airline_code,
            aircraft_type=aircraft_type,
            capacity=capacity,
            manufacturing_date=manufacturing_date
        )
        
        self.aircraft[aircraft.aircraft_id] = aircraft
        
        # Update airline's fleet size
        for airline in self.airlines.values():
            if airline.code == airline_code:
                airline.update_fleet_size(airline.fleet_size + 1)
                break
        
        return aircraft
    
    def get_aircraft(self, aircraft_id: str) -> Optional[Aircraft]:
        """Get an aircraft by ID.
        
        Args:
            aircraft_id: The ID of the aircraft to get
            
        Returns:
            The Aircraft object, or None if not found
        """
        return self.aircraft.get(aircraft_id)
    
    def get_aircraft_by_registration(self, registration: str) -> Optional[Aircraft]:
        """Get an aircraft by registration number.
        
        Args:
            registration: The registration number
            
        Returns:
            The Aircraft object, or None if not found
        """
        for aircraft in self.aircraft.values():
            if aircraft.registration == registration:
                return aircraft
        return None
    
    def get_aircraft_by_airline(self, airline_code: str) -> List[Aircraft]:
        """Get all aircraft for a specific airline.
        
        Args:
            airline_code: The airline code
            
        Returns:
            List of Aircraft objects for the specified airline
        """
        return [aircraft for aircraft in self.aircraft.values() if aircraft.airline_code == airline_code]
    
    def get_available_aircraft(self, airline_code: Optional[str] = None) -> List[Aircraft]:
        """Get all available aircraft.
        
        Args:
            airline_code: Optional airline code to filter by
            
        Returns:
            List of available Aircraft objects
        """
        aircraft_list = [aircraft for aircraft in self.aircraft.values() 
                        if aircraft.status == "AVAILABLE"]
        
        if airline_code:
            aircraft_list = [aircraft for aircraft in aircraft_list 
                           if aircraft.airline_code == airline_code]
        
        return aircraft_list
    
    # Airline management methods
    
    def register_airline(self, 
                        code: str,
                        name: str,
                        country: str,
                        logo_url: Optional[str] = None,
                        contact_email: Optional[str] = None,
                        contact_phone: Optional[str] = None) -> Airline:
        """Register a new airline.
        
        Args:
            code: The airline code
            name: The full name of the airline
            country: The country where the airline is based
            logo_url: URL to the airline's logo
            contact_email: Contact email for the airline
            contact_phone: Contact phone number for the airline
            
        Returns:
            The newly created Airline object
        """
        # Check for duplicate code
        for airline in self.airlines.values():
            if airline.code == code:
                raise ValueError(f"Airline with code {code} already exists")
        
        # Create the airline
        airline = Airline(
            code=code,
            name=name,
            country=country,
            logo_url=logo_url,
            contact_email=contact_email,
            contact_phone=contact_phone
        )
        
        self.airlines[airline.airline_id] = airline
        
        return airline
    
    def get_airline(self, airline_id: str) -> Optional[Airline]:
        """Get an airline by ID.
        
        Args:
            airline_id: The ID of the airline to get
            
        Returns:
            The Airline object, or None if not found
        """
        return self.airlines.get(airline_id)
    
    def get_airline_by_code(self, code: str) -> Optional[Airline]:
        """Get an airline by code.
        
        Args:
            code: The airline code
            
        Returns:
            The Airline object, or None if not found
        """
        for airline in self.airlines.values():
            if airline.code == code:
                return airline
        return None
    
    # Gate management methods
    
    def register_gate(self, 
                     gate_number: str,
                     terminal: str,
                     status: GateStatus = GateStatus.AVAILABLE,
                     aircraft_type_compatibility: Optional[List[str]] = None) -> Gate:
        """Register a new gate.
        
        Args:
            gate_number: The gate number or identifier
            terminal: The terminal where the gate is located
            status: The initial status of the gate
            aircraft_type_compatibility: List of aircraft types compatible with this gate
            
        Returns:
            The newly created Gate object
        """
        # Check for duplicate gate number
        for gate in self.gates.values():
            if gate.gate_number == gate_number and gate.terminal == terminal:
                raise ValueError(f"Gate {gate_number} in terminal {terminal} already exists")
        
        # Create the gate
        gate = Gate(
            gate_number=gate_number,
            terminal=terminal,
            status=status,
            aircraft_type_compatibility=aircraft_type_compatibility
        )
        
        self.gates[gate.gate_id] = gate
        
        return gate
    
    def get_gate(self, gate_id: str) -> Optional[Gate]:
        """Get a gate by ID.
        
        Args:
            gate_id: The ID of the gate to get
            
        Returns:
            The Gate object, or None if not found
        """
        return self.gates.get(gate_id)
    
    def get_gate_by_number(self, gate_number: str, terminal: str) -> Optional[Gate]:
        """Get a gate by number and terminal.
        
        Args:
            gate_number: The gate number
            terminal: The terminal
            
        Returns:
            The Gate object, or None if not found
        """
        for gate in self.gates.values():
            if gate.gate_number == gate_number and gate.terminal == terminal:
                return gate
        return None
    
    def get_available_gates(self, start_time: datetime, end_time: datetime, 
                           terminal: Optional[str] = None) -> List[Gate]:
        """Get all gates available during a specific time period.
        
        Args:
            start_time: The start time
            end_time: The end time
            terminal: Optional terminal to filter by
            
        Returns:
            List of available Gate objects
        """
        gates_list = [gate for gate in self.gates.values() 
                     if gate.is_available_during(start_time, end_time)]
        
        if terminal:
            gates_list = [gate for gate in gates_list if gate.terminal == terminal]
        
        return gates_list
    
    # Route management methods
    
    def register_route(self, 
                      origin: str,
                      destination: str,
                      distance: float,
                      typical_duration: timedelta) -> Route:
        """Register a new route.
        
        Args:
            origin: The origin airport code
            destination: The destination airport code
            distance: The distance between airports in kilometers
            typical_duration: The typical flight duration
            
        Returns:
            The newly created Route object
        """
        # Check for duplicate route
        for route in self.routes.values():
            if route.origin == origin and route.destination == destination:
                raise ValueError(f"Route from {origin} to {destination} already exists")
        
        # Create the route
        route = Route(
            origin=origin,
            destination=destination,
            distance=distance,
            typical_duration=typical_duration
        )
        
        self.routes[route.route_id] = route
        
        return route
    
    def get_route(self, route_id: str) -> Optional[Route]:
        """Get a route by ID.
        
        Args:
            route_id: The ID of the route to get
            
        Returns:
            The Route object, or None if not found
        """
        return self.routes.get(route_id)
    
    def get_route_by_airports(self, origin: str, destination: str) -> Optional[Route]:
        """Get a route by origin and destination airports.
        
        Args:
            origin: The origin airport code
            destination: The destination airport code
            
        Returns:
            The Route object, or None if not found
        """
        for route in self.routes.values():
            if route.origin == origin and route.destination == destination:
                return route
        return None
    
    # Schedule management methods
    
    def add_schedule_entry(self, 
                          flight_number: str,
                          airline_code: str,
                          origin: str,
                          destination: str,
                          departure_time: datetime.time,
                          arrival_time: datetime.time,
                          frequency: ScheduleFrequency,
                          days_of_week: Optional[List[int]] = None,
                          start_date: Optional[datetime] = None,
                          end_date: Optional[datetime] = None,
                          aircraft_type: Optional[str] = None) -> ScheduleEntry:
        """Add a new entry to the schedule.
        
        Args:
            flight_number: The flight number
            airline_code: The airline code
            origin: The origin airport code
            destination: The destination airport code
            departure_time: The scheduled departure time
            arrival_time: The scheduled arrival time
            frequency: The frequency of the flight
            days_of_week: List of days the flight operates (0=Monday, 6=Sunday)
            start_date: The start date of the schedule
            end_date: The end date of the schedule
            aircraft_type: The type of aircraft used
            
        Returns:
            The newly created ScheduleEntry object
        """
        # Validate airline exists
        airline_exists = False
        for airline in self.airlines.values():
            if airline.code == airline_code:
                airline_exists = True
                break
        
        if not airline_exists:
            raise ValueError(f"Airline with code {airline_code} does not exist")
        
        # Create the schedule entry
        entry = ScheduleEntry(
            flight_number=flight_number,
            airline_code=airline_code,
            origin=origin,
            destination=destination,
            departure_time=departure_time,
            arrival_time=arrival_time,
            frequency=frequency,
            days_of_week=days_of_week,
            start_date=start_date,
            end_date=end_date,
            aircraft_type=aircraft_type
        )
        
        self.schedule.add_entry(entry)
        
        return entry
    
    def generate_flights_from_schedule(self, start_date: datetime, end_date: datetime) -> List[Flight]:
        """Generate flights from the schedule for a specific date range.
        
        Args:
            start_date: The start date
            end_date: The end date
            
        Returns:
            List of generated Flight objects
        """
        generated_flights = []
        
        # Iterate through each day in the range
        current_date = start_date
        while current_date <= end_date:
            # Get schedule entries for this date
            entries = self.schedule.get_entries_for_date(current_date)
            
            for entry in entries:
                # Combine date with time to get full datetime
                departure_datetime = datetime.combine(
                    current_date.date(), 
                    entry.departure_time
                )
                
                arrival_datetime = datetime.combine(
                    current_date.date(), 
                    entry.arrival_time
                )
                
                # Handle overnight flights
                if arrival_datetime < departure_datetime:
                    arrival_datetime += timedelta(days=1)
                
                # Check if flight already exists
                existing_flight = self.get_flight_by_number(
                    entry.airline_code, 
                    entry.flight_number, 
                    departure_datetime
                )
                
                if not existing_flight:
                    # Create the flight
                    flight = self.create_flight(
                        flight_number=entry.flight_number,
                        airline_code=entry.airline_code,
                        origin=entry.origin,
                        destination=entry.destination,
                        scheduled_departure=departure_datetime,
                        scheduled_arrival=arrival_datetime,
                        gate=entry.gate
                    )
                    
                    generated_flights.append(flight)
            
            current_date += timedelta(days=1)
        
        return generated_flights
    
    # System-wide methods
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get the overall status of the flight management system.
        
        Returns:
            Dictionary with system status information
        """
        # Count flights by status
        flights_by_status = {}
        for status in FlightStatus:
            flights_by_status[status.name] = len(self.get_flights_by_status(status))
        
        # Count aircraft by status
        aircraft_by_status = {}
        for aircraft in self.aircraft.values():
            if aircraft.status not in aircraft_by_status:
                aircraft_by_status[aircraft.status] = 0
            aircraft_by_status[aircraft.status] += 1
        
        # Count gates by status
        gates_by_status = {}
        for gate in self.gates.values():
            if gate.status.name not in gates_by_status:
                gates_by_status[gate.status.name] = 0
            gates_by_status[gate.status.name] += 1
        
        # Count airlines by status
        airlines_by_status = {}
        for airline in self.airlines.values():
            if airline.status not in airlines_by_status:
                airlines_by_status[airline.status] = 0
            airlines_by_status[airline.status] += 1
        
        return {
            "total_flights": len(self.flights),
            "total_aircraft": len(self.aircraft),
            "total_airlines": len(self.airlines),
            "total_gates": len(self.gates),
            "total_routes": len(self.routes),
            "total_schedule_entries": len(self.schedule.entries),
            "flights_by_status": flights_by_status,
            "aircraft_by_status": aircraft_by_status,
            "gates_by_status": gates_by_status,
            "airlines_by_status": airlines_by_status,
            "timestamp": datetime.now().isoformat()
        }
    
    def get_flight_statistics(self, start_date: Optional[datetime] = None, 
                            end_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Get statistics about flights.
        
        Args:
            start_date: Optional start date for the statistics
            end_date: Optional end date for the statistics
            
        Returns:
            Dictionary with flight statistics
        """
        flights_to_analyze = list(self.flights.values())
        
        # Filter by date range if provided
        if start_date or end_date:
            if start_date:
                flights_to_analyze = [f for f in flights_to_analyze 
                                     if f.scheduled_departure >= start_date]
            if end_date:
                flights_to_analyze = [f for f in flights_to_analyze 
                                     if f.scheduled_departure <= end_date]
        
        # Count flights by airline
        flights_by_airline = {}
        for flight in flights_to_analyze:
            if flight.airline_code not in flights_by_airline:
                flights_by_airline[flight.airline_code] = 0
            flights_by_airline[flight.airline_code] += 1
        
        # Count flights by route
        flights_by_route = {}
        for flight in flights_to_analyze:
            route_key = f"{flight.origin}-{flight.destination}"
            if route_key not in flights_by_route:
                flights_by_route[route_key] = 0
            flights_by_route[route_key] += 1
        
        # Calculate on-time performance
        total_flights = len(flights_to_analyze)
        delayed_flights = len([f for f in flights_to_analyze if f.status == FlightStatus.DELAYED])
        cancelled_flights = len([f for f in flights_to_analyze if f.status == FlightStatus.CANCELLED])
        diverted_flights = len([f for f in flights_to_analyze if f.status == FlightStatus.DIVERTED])
        
        on_time_flights = total_flights - delayed_flights - cancelled_flights - diverted_flights
        on_time_percentage = (on_time_flights / total_flights * 100) if total_flights > 0 else 0
        
        # Calculate average delay for delayed flights
        avg_delay_minutes = 0
        delayed_flight_count = 0
        
        for flight in flights_to_analyze:
            delay = flight.get_delay_duration()
            if delay:
                avg_delay_minutes += delay.total_seconds() / 60
                delayed_flight_count += 1
        
        if delayed_flight_count > 0:
            avg_delay_minutes /= delayed_flight_count
        
        return {
            "total_flights": total_flights,
            "on_time_flights": on_time_flights,
            "delayed_flights": delayed_flights,
            "cancelled_flights": cancelled_flights,
            "diverted_flights": diverted_flights,
            "on_time_percentage": on_time_percentage,
            "average_delay_minutes": avg_delay_minutes,
            "flights_by_airline": flights_by_airline,
            "flights_by_route": flights_by_route,
            "timestamp": datetime.now().isoformat()
        }