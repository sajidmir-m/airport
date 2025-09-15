import unittest
import os
import shutil
import tempfile
from datetime import datetime, timedelta, time
import json

# Add the src directory to the Python path
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from src.flight_management.flight_manager import FlightManager
from src.flight_management.flight import FlightStatus
from src.flight_management.aircraft import AircraftType
from src.flight_management.gate import GateStatus
from src.flight_management.schedule import ScheduleFrequency


class TestFlightManager(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for test data
        self.test_dir = tempfile.mkdtemp()
        self.flight_manager = FlightManager(data_dir=self.test_dir)
        
        # Set up test data
        self.setup_test_data()
    
    def tearDown(self):
        # Remove the temporary directory
        shutil.rmtree(self.test_dir)
    
    def setup_test_data(self):
        # Register an airline
        self.airline = self.flight_manager.register_airline(
            code="TST",
            name="Test Airlines",
            country="Test Country",
            logo_url="https://example.com/logo.png",
            contact_email="contact@testairlines.com",
            contact_phone="+1234567890"
        )
        
        # Register an aircraft
        self.aircraft = self.flight_manager.register_aircraft(
            registration="TST123",
            model="Boeing 737",
            airline_code="TST",
            aircraft_type=AircraftType.NARROW_BODY,
            capacity=180,
            manufacturing_date=datetime(2015, 1, 1)
        )
        
        # Register a gate
        self.gate = self.flight_manager.register_gate(
            gate_number="A1",
            terminal="Terminal 1",
            status=GateStatus.AVAILABLE,
            aircraft_type_compatibility=["NARROW_BODY"]
        )
        
        # Register a route
        self.route = self.flight_manager.register_route(
            origin="JFK",
            destination="LAX",
            distance=3940.0,
            typical_duration=timedelta(hours=6)
        )
        
        # Create a flight
        self.flight = self.flight_manager.create_flight(
            flight_number="101",
            airline_code="TST",
            origin="JFK",
            destination="LAX",
            scheduled_departure=datetime.now() + timedelta(hours=2),
            scheduled_arrival=datetime.now() + timedelta(hours=8),
            aircraft_id=self.aircraft.aircraft_id,
            gate="A1"
        )
    
    def test_flight_creation_and_retrieval(self):
        # Test flight creation
        flight = self.flight_manager.create_flight(
            flight_number="202",
            airline_code="TST",
            origin="LAX",
            destination="JFK",
            scheduled_departure=datetime.now() + timedelta(hours=3),
            scheduled_arrival=datetime.now() + timedelta(hours=9)
        )
        
        # Test flight retrieval by ID
        retrieved_flight = self.flight_manager.get_flight(flight.flight_id)
        self.assertIsNotNone(retrieved_flight)
        self.assertEqual(retrieved_flight.flight_number, "202")
        
        # Test flight retrieval by number
        retrieved_flight = self.flight_manager.get_flight_by_number("TST", "202")
        self.assertIsNotNone(retrieved_flight)
        self.assertEqual(retrieved_flight.flight_id, flight.flight_id)
    
    def test_flight_status_updates(self):
        # Test updating flight status
        updated_flight = self.flight_manager.update_flight_status(
            self.flight.flight_id, 
            FlightStatus.BOARDING, 
            "Boarding started"
        )
        
        self.assertEqual(updated_flight.status, FlightStatus.BOARDING)
        
        # Test flight delay
        new_departure = self.flight.scheduled_departure + timedelta(hours=1)
        delayed_flight = self.flight_manager.delay_flight(
            self.flight.flight_id,
            new_departure,
            "Weather conditions"
        )
        
        self.assertEqual(delayed_flight.status, FlightStatus.DELAYED)
        self.assertEqual(delayed_flight.actual_departure, new_departure)
        
        # Test flight cancellation
        cancelled_flight = self.flight_manager.cancel_flight(
            self.flight.flight_id,
            "Mechanical issues"
        )
        
        self.assertEqual(cancelled_flight.status, FlightStatus.CANCELLED)
    
    def test_aircraft_assignment(self):
        # Register another aircraft
        aircraft2 = self.flight_manager.register_aircraft(
            registration="TST456",
            model="Airbus A320",
            airline_code="TST",
            aircraft_type=AircraftType.NARROW_BODY,
            capacity=150
        )
        
        # Create a flight without aircraft
        flight = self.flight_manager.create_flight(
            flight_number="303",
            airline_code="TST",
            origin="JFK",
            destination="MIA",
            scheduled_departure=datetime.now() + timedelta(hours=4),
            scheduled_arrival=datetime.now() + timedelta(hours=7)
        )
        
        # Assign aircraft to flight
        updated_flight = self.flight_manager.assign_aircraft_to_flight(
            flight.flight_id,
            aircraft2.aircraft_id
        )
        
        self.assertEqual(updated_flight.aircraft_id, aircraft2.aircraft_id)
        
        # Check aircraft assignment
        updated_aircraft = self.flight_manager.get_aircraft(aircraft2.aircraft_id)
        self.assertEqual(updated_aircraft.assigned_flight, flight.flight_id)
    
    def test_gate_assignment(self):
        # Register another gate
        gate2 = self.flight_manager.register_gate(
            gate_number="B2",
            terminal="Terminal 2",
            status=GateStatus.AVAILABLE
        )
        
        # Create a flight without gate
        flight = self.flight_manager.create_flight(
            flight_number="404",
            airline_code="TST",
            origin="JFK",
            destination="ORD",
            scheduled_departure=datetime.now() + timedelta(hours=5),
            scheduled_arrival=datetime.now() + timedelta(hours=7)
        )
        
        # Assign gate to flight
        updated_flight = self.flight_manager.assign_gate_to_flight(
            flight.flight_id,
            "B2"
        )
        
        self.assertEqual(updated_flight.gate, "B2")
        
        # Check gate assignment
        gate = None
        for g in self.flight_manager.gates.values():
            if g.gate_number == "B2":
                gate = g
                break
        
        self.assertIsNotNone(gate)
        self.assertEqual(gate.status, GateStatus.RESERVED)
    
    def test_flight_filtering(self):
        # Create additional flights for testing filters
        flight2 = self.flight_manager.create_flight(
            flight_number="505",
            airline_code="TST",
            origin="JFK",
            destination="SFO",
            scheduled_departure=datetime.now() + timedelta(hours=3),
            scheduled_arrival=datetime.now() + timedelta(hours=9)
        )
        
        flight3 = self.flight_manager.create_flight(
            flight_number="606",
            airline_code="TST",
            origin="LAX",
            destination="JFK",
            scheduled_departure=datetime.now() + timedelta(hours=4),
            scheduled_arrival=datetime.now() + timedelta(hours=10)
        )
        
        # Test filtering by airline
        airline_flights = self.flight_manager.get_flights_by_airline("TST")
        self.assertEqual(len(airline_flights), 4)  # Including the flight from setup
        
        # Test filtering by route
        route_flights = self.flight_manager.get_flights_by_route("JFK", "LAX")
        self.assertEqual(len(route_flights), 1)
        self.assertEqual(route_flights[0].flight_id, self.flight.flight_id)
        
        # Test filtering by date range
        start_date = datetime.now()
        end_date = datetime.now() + timedelta(hours=12)
        date_flights = self.flight_manager.get_flights_by_date_range(start_date, end_date)
        self.assertEqual(len(date_flights), 4)  # All flights are within this range
        
        # Test departures from an airport
        jfk_departures = self.flight_manager.get_departures("JFK")
        self.assertEqual(len(jfk_departures), 3)  # flight1, flight2 from JFK
        
        # Test arrivals to an airport
        jfk_arrivals = self.flight_manager.get_arrivals("JFK")
        self.assertEqual(len(jfk_arrivals), 1)  # Only flight3 arrives at JFK
    
    def test_schedule_management(self):
        # Add a schedule entry
        entry = self.flight_manager.add_schedule_entry(
            flight_number="707",
            airline_code="TST",
            origin="JFK",
            destination="BOS",
            departure_time=time(8, 0),  # 8:00 AM
            arrival_time=time(9, 30),   # 9:30 AM
            frequency=ScheduleFrequency.DAILY,
            days_of_week=[0, 1, 2, 3, 4]  # Monday to Friday
        )
        
        self.assertIsNotNone(entry)
        self.assertEqual(entry.flight_number, "707")
        
        # Generate flights from schedule
        start_date = datetime.now()
        end_date = datetime.now() + timedelta(days=7)
        generated_flights = self.flight_manager.generate_flights_from_schedule(start_date, end_date)
        
        # Check if flights were generated for weekdays only
        weekday_count = 0
        for i in range(7):
            day = (start_date + timedelta(days=i)).weekday()
            if day < 5:  # Monday to Friday
                weekday_count += 1
        
        self.assertEqual(len(generated_flights), weekday_count)
    
    def test_save_and_load_data(self):
        # Save the current state
        self.flight_manager.save_data()
        
        # Create a new flight manager with the same data directory
        new_manager = FlightManager(data_dir=self.test_dir)
        
        # Check if data was loaded correctly
        self.assertEqual(len(new_manager.flights), len(self.flight_manager.flights))
        self.assertEqual(len(new_manager.aircraft), len(self.flight_manager.aircraft))
        self.assertEqual(len(new_manager.airlines), len(self.flight_manager.airlines))
        self.assertEqual(len(new_manager.gates), len(self.flight_manager.gates))
        self.assertEqual(len(new_manager.routes), len(self.flight_manager.routes))
        
        # Check if we can retrieve the flight
        retrieved_flight = new_manager.get_flight(self.flight.flight_id)
        self.assertIsNotNone(retrieved_flight)
        self.assertEqual(retrieved_flight.flight_number, self.flight.flight_number)
    
    def test_system_status_and_statistics(self):
        # Test system status
        status = self.flight_manager.get_system_status()
        self.assertIsNotNone(status)
        self.assertEqual(status["total_flights"], 1)  # Only one flight from setup
        self.assertEqual(status["total_aircraft"], 1)
        self.assertEqual(status["total_airlines"], 1)
        self.assertEqual(status["total_gates"], 1)
        self.assertEqual(status["total_routes"], 1)
        
        # Test flight statistics
        stats = self.flight_manager.get_flight_statistics()
        self.assertIsNotNone(stats)
        self.assertEqual(stats["total_flights"], 1)
        self.assertEqual(stats["flights_by_airline"]["TST"], 1)
        self.assertEqual(stats["flights_by_route"]["JFK-LAX"], 1)


if __name__ == "__main__":
    unittest.main()