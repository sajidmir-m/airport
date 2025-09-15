from typing import Dict, Any, Optional, List
import uuid
from datetime import datetime, timedelta, time
from enum import Enum, auto


class ScheduleFrequency(Enum):
    """Enum representing different schedule frequencies."""
    DAILY = auto()        # Flight operates every day
    WEEKDAYS = auto()     # Flight operates on weekdays (Monday to Friday)
    WEEKENDS = auto()     # Flight operates on weekends (Saturday and Sunday)
    WEEKLY = auto()       # Flight operates once a week
    CUSTOM = auto()       # Custom schedule with specific days


class ScheduleEntry:
    """Class representing a single entry in a flight schedule."""
    
    def __init__(self, 
                 flight_number: str,
                 airline_code: str,
                 origin: str,
                 destination: str,
                 departure_time: time,
                 arrival_time: time,
                 frequency: ScheduleFrequency,
                 days_of_week: Optional[List[int]] = None,  # 0=Monday, 6=Sunday
                 start_date: Optional[datetime] = None,
                 end_date: Optional[datetime] = None,
                 aircraft_type: Optional[str] = None,
                 entry_id: Optional[str] = None):
        """Initialize a new schedule entry.
        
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
            entry_id: Unique identifier for the entry (generated if not provided)
        """
        self.entry_id = entry_id or str(uuid.uuid4())
        self.flight_number = flight_number
        self.airline_code = airline_code
        self.full_flight_number = f"{airline_code}{flight_number}"
        self.origin = origin
        self.destination = destination
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        self.frequency = frequency
        
        # Set days of week based on frequency if not provided
        if days_of_week is None:
            if frequency == ScheduleFrequency.DAILY:
                self.days_of_week = list(range(7))  # All days
            elif frequency == ScheduleFrequency.WEEKDAYS:
                self.days_of_week = list(range(5))  # Monday to Friday
            elif frequency == ScheduleFrequency.WEEKENDS:
                self.days_of_week = [5, 6]  # Saturday and Sunday
            else:
                self.days_of_week = []  # Empty list for other frequencies
        else:
            self.days_of_week = days_of_week
        
        self.start_date = start_date
        self.end_date = end_date
        self.aircraft_type = aircraft_type
        self.is_active = True
        self.gate = None  # Gate assignment
        self.notes = ""
        self.last_updated = datetime.now()
    
    def set_days_of_week(self, days: List[int]) -> None:
        """Set the days of the week the flight operates.
        
        Args:
            days: List of days (0=Monday, 6=Sunday)
        """
        for day in days:
            if day < 0 or day > 6:
                raise ValueError("Days must be between 0 (Monday) and 6 (Sunday)")
        
        self.days_of_week = days
        
        # Update frequency based on days
        if sorted(days) == list(range(7)):
            self.frequency = ScheduleFrequency.DAILY
        elif sorted(days) == list(range(5)):
            self.frequency = ScheduleFrequency.WEEKDAYS
        elif sorted(days) == [5, 6]:
            self.frequency = ScheduleFrequency.WEEKENDS
        elif len(days) == 1:
            self.frequency = ScheduleFrequency.WEEKLY
        else:
            self.frequency = ScheduleFrequency.CUSTOM
        
        self.last_updated = datetime.now()
    
    def set_schedule_period(self, start_date: datetime, end_date: datetime) -> None:
        """Set the start and end dates for the schedule.
        
        Args:
            start_date: The start date
            end_date: The end date
        """
        if end_date < start_date:
            raise ValueError("End date must be after start date")
        
        self.start_date = start_date
        self.end_date = end_date
        self.last_updated = datetime.now()
    
    def assign_gate(self, gate: str) -> None:
        """Assign a gate to the scheduled flight.
        
        Args:
            gate: The gate identifier
        """
        self.gate = gate
        self.last_updated = datetime.now()
    
    def set_aircraft_type(self, aircraft_type: str) -> None:
        """Set the aircraft type for the scheduled flight.
        
        Args:
            aircraft_type: The aircraft type
        """
        self.aircraft_type = aircraft_type
        self.last_updated = datetime.now()
    
    def deactivate(self) -> None:
        """Deactivate this schedule entry."""
        self.is_active = False
        self.last_updated = datetime.now()
    
    def activate(self) -> None:
        """Activate this schedule entry."""
        self.is_active = True
        self.last_updated = datetime.now()
    
    def add_note(self, note: str) -> None:
        """Add a note to the schedule entry.
        
        Args:
            note: The note to add
        """
        self.notes = f"{datetime.now().isoformat()}: {note}\n{self.notes}"
        self.last_updated = datetime.now()
    
    def operates_on_date(self, date: datetime) -> bool:
        """Check if the flight operates on a specific date.
        
        Args:
            date: The date to check
            
        Returns:
            True if the flight operates on the given date, False otherwise
        """
        if not self.is_active:
            return False
        
        if self.start_date and date.date() < self.start_date.date():
            return False
        
        if self.end_date and date.date() > self.end_date.date():
            return False
        
        # Check if the day of the week matches
        # datetime.weekday() returns 0 for Monday, 6 for Sunday
        return date.weekday() in self.days_of_week
    
    def get_next_flight_date(self, from_date: datetime = None) -> Optional[datetime]:
        """Get the next date when this flight will operate.
        
        Args:
            from_date: The date to start looking from (defaults to today)
            
        Returns:
            The next date the flight operates, or None if it won't operate again
        """
        if not self.is_active:
            return None
        
        if from_date is None:
            from_date = datetime.now()
        
        if self.end_date and from_date.date() > self.end_date.date():
            return None
        
        # Check the next 7 days
        for i in range(7):
            check_date = from_date + timedelta(days=i)
            if self.operates_on_date(check_date):
                # Combine the date with the departure time
                flight_datetime = datetime.combine(
                    check_date.date(), 
                    self.departure_time
                )
                return flight_datetime
        
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the schedule entry to a dictionary representation.
        
        Returns:
            Dictionary representation of the schedule entry
        """
        return {
            "entry_id": self.entry_id,
            "flight_number": self.flight_number,
            "airline_code": self.airline_code,
            "full_flight_number": self.full_flight_number,
            "origin": self.origin,
            "destination": self.destination,
            "departure_time": self.departure_time.isoformat(),
            "arrival_time": self.arrival_time.isoformat(),
            "frequency": self.frequency.name,
            "days_of_week": self.days_of_week,
            "start_date": self.start_date.isoformat() if self.start_date else None,
            "end_date": self.end_date.isoformat() if self.end_date else None,
            "aircraft_type": self.aircraft_type,
            "is_active": self.is_active,
            "gate": self.gate,
            "notes": self.notes,
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ScheduleEntry':
        """Create a ScheduleEntry instance from a dictionary.
        
        Args:
            data: Dictionary containing schedule entry data
            
        Returns:
            A new ScheduleEntry instance
        """
        entry = cls(
            flight_number=data["flight_number"],
            airline_code=data["airline_code"],
            origin=data["origin"],
            destination=data["destination"],
            departure_time=time.fromisoformat(data["departure_time"]),
            arrival_time=time.fromisoformat(data["arrival_time"]),
            frequency=ScheduleFrequency[data["frequency"]],
            days_of_week=data.get("days_of_week"),
            start_date=datetime.fromisoformat(data["start_date"]) if data.get("start_date") else None,
            end_date=datetime.fromisoformat(data["end_date"]) if data.get("end_date") else None,
            aircraft_type=data.get("aircraft_type"),
            entry_id=data["entry_id"]
        )
        
        entry.is_active = data.get("is_active", True)
        entry.gate = data.get("gate")
        entry.notes = data.get("notes", "")
        entry.last_updated = datetime.fromisoformat(data["last_updated"])
        
        return entry
    
    def __str__(self) -> str:
        """Return a string representation of the schedule entry.
        
        Returns:
            String representation of the schedule entry
        """
        days_str = ", ".join(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][d] for d in self.days_of_week)
        return f"{self.full_flight_number}: {self.origin} to {self.destination}, " \
               f"Departs: {self.departure_time}, Days: {days_str}"


class Schedule:
    """Class representing a flight schedule in the airport system."""
    
    def __init__(self, name: str = "Master Schedule", schedule_id: Optional[str] = None):
        """Initialize a new schedule.
        
        Args:
            name: The name of the schedule
            schedule_id: Unique identifier for the schedule (generated if not provided)
        """
        self.schedule_id = schedule_id or str(uuid.uuid4())
        self.name = name
        self.entries: Dict[str, ScheduleEntry] = {}  # Dictionary of schedule entries by ID
        self.last_updated = datetime.now()
    
    def add_entry(self, entry: ScheduleEntry) -> None:
        """Add a schedule entry.
        
        Args:
            entry: The schedule entry to add
        """
        self.entries[entry.entry_id] = entry
        self.last_updated = datetime.now()
    
    def remove_entry(self, entry_id: str) -> bool:
        """Remove a schedule entry.
        
        Args:
            entry_id: The ID of the entry to remove
            
        Returns:
            True if the entry was removed, False if not found
        """
        if entry_id in self.entries:
            del self.entries[entry_id]
            self.last_updated = datetime.now()
            return True
        return False
    
    def get_entry(self, entry_id: str) -> Optional[ScheduleEntry]:
        """Get a schedule entry by ID.
        
        Args:
            entry_id: The ID of the entry to get
            
        Returns:
            The schedule entry, or None if not found
        """
        return self.entries.get(entry_id)
    
    def get_entries_by_flight(self, airline_code: str, flight_number: str) -> List[ScheduleEntry]:
        """Get all schedule entries for a specific flight.
        
        Args:
            airline_code: The airline code
            flight_number: The flight number
            
        Returns:
            List of schedule entries for the flight
        """
        return [entry for entry in self.entries.values() 
                if entry.airline_code == airline_code and entry.flight_number == flight_number]
    
    def get_entries_by_route(self, origin: str, destination: str) -> List[ScheduleEntry]:
        """Get all schedule entries for a specific route.
        
        Args:
            origin: The origin airport code
            destination: The destination airport code
            
        Returns:
            List of schedule entries for the route
        """
        return [entry for entry in self.entries.values() 
                if entry.origin == origin and entry.destination == destination]
    
    def get_entries_by_airline(self, airline_code: str) -> List[ScheduleEntry]:
        """Get all schedule entries for a specific airline.
        
        Args:
            airline_code: The airline code
            
        Returns:
            List of schedule entries for the airline
        """
        return [entry for entry in self.entries.values() if entry.airline_code == airline_code]
    
    def get_entries_for_date(self, date: datetime) -> List[ScheduleEntry]:
        """Get all schedule entries that operate on a specific date.
        
        Args:
            date: The date to check
            
        Returns:
            List of schedule entries that operate on the date
        """
        return [entry for entry in self.entries.values() if entry.operates_on_date(date)]
    
    def get_departures_for_date(self, date: datetime, airport_code: str) -> List[ScheduleEntry]:
        """Get all departures from a specific airport on a specific date.
        
        Args:
            date: The date to check
            airport_code: The airport code
            
        Returns:
            List of schedule entries for departures from the airport on the date
        """
        return [entry for entry in self.entries.values() 
                if entry.operates_on_date(date) and entry.origin == airport_code]
    
    def get_arrivals_for_date(self, date: datetime, airport_code: str) -> List[ScheduleEntry]:
        """Get all arrivals to a specific airport on a specific date.
        
        Args:
            date: The date to check
            airport_code: The airport code
            
        Returns:
            List of schedule entries for arrivals to the airport on the date
        """
        return [entry for entry in self.entries.values() 
                if entry.operates_on_date(date) and entry.destination == airport_code]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the schedule to a dictionary representation.
        
        Returns:
            Dictionary representation of the schedule
        """
        return {
            "schedule_id": self.schedule_id,
            "name": self.name,
            "entries": {entry_id: entry.to_dict() for entry_id, entry in self.entries.items()},
            "last_updated": self.last_updated.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Schedule':
        """Create a Schedule instance from a dictionary.
        
        Args:
            data: Dictionary containing schedule data
            
        Returns:
            A new Schedule instance
        """
        schedule = cls(
            name=data["name"],
            schedule_id=data["schedule_id"]
        )
        
        for entry_id, entry_data in data.get("entries", {}).items():
            schedule.entries[entry_id] = ScheduleEntry.from_dict(entry_data)
        
        schedule.last_updated = datetime.fromisoformat(data["last_updated"])
        
        return schedule
    
    def __str__(self) -> str:
        """Return a string representation of the schedule.
        
        Returns:
            String representation of the schedule
        """
        return f"Schedule: {self.name}, Entries: {len(self.entries)}"