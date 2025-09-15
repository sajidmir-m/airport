from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
import logging
from enum import Enum, auto
import json
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class TerminalInfo:
    """Information about an airport terminal."""
    terminal_id: str
    name: str
    num_check_in_counters: int
    num_security_lanes: int
    num_baggage_carousels: int
    international: bool
    domestic: bool
    annual_passenger_capacity: int
    peak_hour_capacity: int
    airlines: List[str] = field(default_factory=list)
    features: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BHSZone:
    """Information about a Baggage Handling System zone."""
    zone_id: str
    name: str
    terminal_id: str
    zone_type: str  # check-in, screening, sortation, makeup, claim, etc.
    capacity_bags_per_hour: int
    length_meters: float
    num_devices: int
    has_ebs: bool = False  # Early Bag Storage
    has_atrs: bool = False  # Automatic Tag Readers
    has_eds: bool = False  # Explosive Detection System
    has_rfid: bool = False  # RFID readers
    features: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TransferRoute:
    """Information about a baggage transfer route."""
    route_id: str
    origin_terminal: str
    destination_terminal: str
    via_zones: List[str]
    distance_meters: float
    typical_transit_time_minutes: int
    requires_customs: bool = False
    requires_security: bool = False
    features: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AirportConfig:
    """Configuration for an airport."""
    airport_code: str
    name: str
    city: str
    country: str
    terminals: List[TerminalInfo]
    bhs_zones: List[BHSZone]
    transfer_routes: List[TransferRoute]
    annual_passenger_traffic: int
    annual_baggage_volume: int
    peak_hour_flights: int
    international_domestic_ratio: float  # 0.0 = all domestic, 1.0 = all international
    transfer_percentage: float  # 0-100%
    timezone: str
    features: Dict[str, Any] = field(default_factory=dict)


class PNYAirport:
    """Puducherry Airport (PNY) implementation."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = self._create_config()
        self.logger.info(f"Initialized {self.__class__.__name__} configuration")
        
    def _create_config(self) -> AirportConfig:
        """Create the configuration for Puducherry Airport."""
        
        # Define terminals
        terminals = [
            TerminalInfo(
                terminal_id="T1",
                name="Terminal 1",
                num_check_in_counters=8,
                num_security_lanes=2,
                num_baggage_carousels=1,
                international=False,
                domestic=True,
                annual_passenger_capacity=650000,
                peak_hour_capacity=300,
                airlines=["6E", "SG", "AI"],  # IndiGo, SpiceJet, Air India
                features={
                    "renovation_status": "Modernization planned",
                    "connectivity": ["Road", "Taxi"],
                    "facilities": ["Basic Retail", "Café"]
                }
            )
        ]
        
        # Define BHS zones
        bhs_zones = [
            BHSZone(
                zone_id="T1-CHECK",
                name="T1 Check-in Area",
                terminal_id="T1",
                zone_type="check-in",
                capacity_bags_per_hour=300,
                length_meters=30,
                num_devices=8,
                has_atrs=True,
                has_rfid=False,
                features={
                    "num_induction_points": 2,
                    "self_bag_drop": False,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T1-SCREEN",
                name="T1 Screening Area",
                terminal_id="T1",
                zone_type="screening",
                capacity_bags_per_hour=350,
                length_meters=20,
                num_devices=2,
                has_eds=True,
                has_rfid=False,
                features={
                    "eds_level": 3,
                    "redundancy": "N+0",
                    "recirculation_loops": 1,
                    "advanced_analytics": False
                }
            ),
            BHSZone(
                zone_id="T1-SORT",
                name="T1 Sortation Area",
                terminal_id="T1",
                zone_type="sortation",
                capacity_bags_per_hour=400,
                length_meters=25,
                num_devices=4,
                has_rfid=False,
                features={
                    "sorter_type": "Belt",
                    "num_destinations": 4,
                    "recirculation_capacity": 0,
                    "advanced_controls": False
                }
            ),
            BHSZone(
                zone_id="T1-MAKEUP",
                name="T1 Make-up Area",
                terminal_id="T1",
                zone_type="makeup",
                capacity_bags_per_hour=400,
                length_meters=20,
                num_devices=2,
                has_rfid=False,
                features={
                    "carousel_type": "Flat",
                    "lateral_devices": 0
                }
            ),
            BHSZone(
                zone_id="T1-CLAIM",
                name="T1 Claim Area",
                terminal_id="T1",
                zone_type="claim",
                capacity_bags_per_hour=400,
                length_meters=25,
                num_devices=1,
                has_rfid=False,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 1,
                    "first_bag_notification": False
                }
            )
        ]
        
        # Define transfer routes (minimal for small airport)
        transfer_routes = [
            TransferRoute(
                route_id="T1-T1-DOM-DOM",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-SORT"],
                distance_meters=30,
                typical_transit_time_minutes=5,
                requires_security=False,
                features={
                    "bottlenecks": [],
                    "automation_level": "Low",
                    "transfer_type": "Domestic to Domestic"
                }
            )
        ]
        
        # Create airport configuration
        return AirportConfig(
            airport_code="PNY",
            name="Puducherry Airport",
            city="Puducherry",
            country="India",
            terminals=terminals,
            bhs_zones=bhs_zones,
            transfer_routes=transfer_routes,
            annual_passenger_traffic=500000,  # ~500k passengers
            annual_baggage_volume=350000,  # ~350k bags
            peak_hour_flights=3,
            international_domestic_ratio=0.0,  # 0% international, 100% domestic
            transfer_percentage=2.0,  # 2% transfer passengers
            timezone="Asia/Kolkata",
            features={
                "airport_type": "Domestic",
                "runways": 1,
                "operating_hours": "6:00-22:00",
                "peak_seasons": ["Winter", "Summer"],
                "special_considerations": [
                    "Small regional airport",
                    "Limited flight schedule",
                    "Tourism destination"
                ],
                "modernization_status": "Basic, planned upgrades",
                "bhs_technology_level": "Basic",
                "sustainability_features": []
            }
        )
        
    def get_config(self) -> AirportConfig:
        """Get the airport configuration."""
        return self.config
        
    def get_terminal_info(self, terminal_id: str) -> Optional[TerminalInfo]:
        """Get information about a specific terminal."""
        for terminal in self.config.terminals:
            if terminal.terminal_id == terminal_id:
                return terminal
        return None
        
    def get_bhs_zone(self, zone_id: str) -> Optional[BHSZone]:
        """Get information about a specific BHS zone."""
        for zone in self.config.bhs_zones:
            if zone.zone_id == zone_id:
                return zone
        return None
        
    def get_transfer_route(self, route_id: str) -> Optional[TransferRoute]:
        """Get information about a specific transfer route."""
        for route in self.config.transfer_routes:
            if route.route_id == route_id:
                return route
        return None
        
    def get_zones_by_terminal(self, terminal_id: str) -> List[BHSZone]:
        """Get all BHS zones in a specific terminal."""
        return [zone for zone in self.config.bhs_zones if zone.terminal_id == terminal_id]
        
    def get_zones_by_type(self, zone_type: str) -> List[BHSZone]:
        """Get all BHS zones of a specific type."""
        return [zone for zone in self.config.bhs_zones if zone.zone_type == zone_type]
        
    def get_transfer_routes_from_terminal(self, terminal_id: str) -> List[TransferRoute]:
        """Get all transfer routes originating from a specific terminal."""
        return [route for route in self.config.transfer_routes if route.origin_terminal == terminal_id]
        
    def get_transfer_routes_to_terminal(self, terminal_id: str) -> List[TransferRoute]:
        """Get all transfer routes destined for a specific terminal."""
        return [route for route in self.config.transfer_routes if route.destination_terminal == terminal_id]
        
    def get_transfer_route_between_terminals(self, origin_terminal: str, destination_terminal: str) -> Optional[TransferRoute]:
        """Get the transfer route between two specific terminals."""
        for route in self.config.transfer_routes:
            if route.origin_terminal == origin_terminal and route.destination_terminal == destination_terminal:
                return route
        return None
        
    def get_total_bhs_capacity(self) -> int:
        """Get the total BHS capacity in bags per hour."""
        return sum(zone.capacity_bags_per_hour for zone in self.config.bhs_zones)
        
    def get_total_sortation_capacity(self) -> int:
        """Get the total sortation capacity in bags per hour."""
        return sum(zone.capacity_bags_per_hour for zone in self.config.bhs_zones if zone.zone_type == "sortation")
        
    def get_total_makeup_capacity(self) -> int:
        """Get the total makeup capacity in bags per hour."""
        return sum(zone.capacity_bags_per_hour for zone in self.config.bhs_zones if zone.zone_type == "makeup")
        
    def get_total_claim_capacity(self) -> int:
        """Get the total claim capacity in bags per hour."""
        return sum(zone.capacity_bags_per_hour for zone in self.config.bhs_zones if zone.zone_type == "claim")
        
    def get_total_screening_capacity(self) -> int:
        """Get the total screening capacity in bags per hour."""
        return sum(zone.capacity_bags_per_hour for zone in self.config.bhs_zones if zone.zone_type == "screening")
        
    def get_total_check_in_capacity(self) -> int:
        """Get the total check-in capacity in bags per hour."""
        return sum(zone.capacity_bags_per_hour for zone in self.config.bhs_zones if zone.zone_type == "check-in")
        
    def get_total_ebs_capacity(self) -> int:
        """Get the total Early Bag Storage capacity."""
        ebs_zones = [zone for zone in self.config.bhs_zones if zone.has_ebs]
        if not ebs_zones:
            return 0
        return sum(zone.features.get("storage_capacity", 0) for zone in ebs_zones if "storage_capacity" in zone.features)
        
    def get_bottleneck_zones(self) -> List[BHSZone]:
        """Get potential bottleneck zones based on capacity analysis."""
        bottlenecks = []
        
        # Check for screening bottlenecks
        check_in_capacity = self.get_total_check_in_capacity()
        screening_capacity = self.get_total_screening_capacity()
        if screening_capacity < check_in_capacity * 0.9:  # If screening capacity is less than 90% of check-in
            bottlenecks.extend(self.get_zones_by_type("screening"))
            
        # Check for sortation bottlenecks
        if self.get_total_sortation_capacity() < screening_capacity * 0.9:
            bottlenecks.extend(self.get_zones_by_type("sortation"))
            
        # Check for makeup bottlenecks
        if self.get_total_makeup_capacity() < self.get_total_sortation_capacity() * 0.9:
            bottlenecks.extend(self.get_zones_by_type("makeup"))
            
        return bottlenecks
        
    def get_airport_summary(self) -> Dict[str, Any]:
        """Get a summary of the airport configuration."""
        return {
            "airport_code": self.config.airport_code,
            "name": self.config.name,
            "terminals": len(self.config.terminals),
            "bhs_zones": len(self.config.bhs_zones),
            "transfer_routes": len(self.config.transfer_routes),
            "annual_passenger_traffic": self.config.annual_passenger_traffic,
            "annual_baggage_volume": self.config.annual_baggage_volume,
            "total_bhs_capacity": self.get_total_bhs_capacity(),
            "total_ebs_capacity": self.get_total_ebs_capacity(),
            "international_domestic_ratio": self.config.international_domestic_ratio,
            "transfer_percentage": self.config.transfer_percentage
        }
        
    def to_json(self) -> str:
        """Convert the airport configuration to JSON."""
        # Custom JSON encoder to handle dataclasses and enums
        class AirportConfigEncoder(json.JSONEncoder):
            def default(self, obj):
                if hasattr(obj, "__dataclass_fields__"):
                    return {k: v for k, v in obj.__dict__.items() if k != "__dataclass_fields__"}
                elif isinstance(obj, Enum):
                    return obj.name
                return super().default(obj)
                
        return json.dumps(self.config, cls=AirportConfigEncoder, indent=2)
        
    def get_jam_hotspots(self) -> List[Dict[str, Any]]:
        """Get potential jam hotspots based on airport configuration."""
        hotspots = []
        
        # Check screening area
        for zone in self.get_zones_by_type("screening"):
            if zone.has_eds:
                hotspots.append({
                    "zone_id": zone.zone_id,
                    "name": zone.name,
                    "risk_level": "Low",
                    "reason": "Single EDS with limited recirculation",
                    "recommended_sensors": ["Photo eye", "Queue length"]
                })
                
        # Check sortation area
        for zone in self.get_zones_by_type("sortation"):
            hotspots.append({
                "zone_id": zone.zone_id,
                "name": zone.name,
                "risk_level": "Low",
                "reason": "Simple belt sorter with limited merge points",
                "recommended_sensors": ["Photo eye", "Motor current"]
            })
                
        return hotspots
        
    def get_ai_implementation_plan(self) -> Dict[str, Any]:
        """Get an AI implementation plan specific to this airport."""
        return {
            "priority_use_cases": [
                {
                    "name": "Basic Baggage Tracking",
                    "description": "Implement simple barcode-based tracking system",
                    "target_zones": ["T1-CHECK", "T1-SCREEN", "T1-SORT", "T1-MAKEUP", "T1-CLAIM"],
                    "expected_benefit": "80% visibility into baggage location",
                    "implementation_complexity": "Low",
                    "required_sensors": ["Barcode scanners at key points"]
                },
                {
                    "name": "Simple Queue Monitoring",
                    "description": "Monitor check-in and screening queues",
                    "target_zones": ["T1-CHECK", "T1-SCREEN"],
                    "expected_benefit": "25% better staff allocation",
                    "implementation_complexity": "Low",
                    "required_sensors": ["Queue length sensors", "Processing time"]
                },
                {
                    "name": "Basic Throughput Monitoring",
                    "description": "Track baggage throughput at key points",
                    "target_zones": ["T1-CHECK", "T1-SCREEN", "T1-SORT"],
                    "expected_benefit": "Real-time visibility into system performance",
                    "implementation_complexity": "Low",
                    "required_sensors": ["Throughput counters"]
                },
                {
                    "name": "Simple Passenger Notification",
                    "description": "Basic SMS/app notifications for baggage status",
                    "target_zones": ["T1-CLAIM"],
                    "expected_benefit": "30% increase in passenger satisfaction",
                    "implementation_complexity": "Low",
                    "required_sensors": ["Barcode scanners at claim"]
                }
            ],
            "implementation_phases": [
                {
                    "phase": "1",
                    "duration_months": 1,
                    "focus": "Basic sensor deployment",
                    "deliverables": ["Barcode scanners", "Simple data collection"]
                },
                {
                    "phase": "2",
                    "duration_months": 2,
                    "focus": "Data integration and basic analytics",
                    "deliverables": ["Basic dashboard", "Simple alerts"]
                },
                {
                    "phase": "3",
                    "duration_months": 1,
                    "focus": "Passenger notification system",
                    "deliverables": ["SMS notifications", "Simple mobile interface"]
                }
            ],
            "key_stakeholders": [
                "Airports Authority of India",
                "IndiGo and SpiceJet (Major Carriers)",
                "Bureau of Civil Aviation Security (BCAS)",
                "Local Tourism Department"
            ],
            "expected_outcomes": {
                "dwell_time_reduction": "15%",
                "jam_reduction": "10%",
                "transfer_success_improvement": "5%",
                "passenger_satisfaction_increase": "25%",
                "operational_cost_reduction": "10%"
            },
            "special_considerations": [
                "Limited budget for implementation",
                "Basic infrastructure with minimal automation",
                "Focus on cost-effective solutions",
                "Potential for future expansion"
            ]
        }
        
    def get_kpi_targets(self) -> Dict[str, Any]:
        """Get KPI targets specific to this airport."""
        return {
            "operational_kpis": {
                "average_dwell_time_minutes": {
                    "current": 20,
                    "target": 17,
                    "improvement": "15%"
                },
                "jam_incidents_per_day": {
                    "current": 1,
                    "target": 0.5,
                    "improvement": "50%"
                },
                "mean_time_to_repair_minutes": {
                    "current": 30,
                    "target": 20,
                    "improvement": "33%"
                },
                "tag_read_rate_percent": {
                    "current": 92,
                    "target": 97,
                    "improvement": "5.4%"
                },
                "transfer_success_rate_percent": {
                    "current": 95,
                    "target": 98,
                    "improvement": "3.2%"
                },
                "mishandled_bags_per_1000": {
                    "current": 5,
                    "target": 3,
                    "improvement": "40%"
                },
                "peak_hour_throughput_bags": {
                    "current": 250,
                    "target": 300,
                    "improvement": "20%"
                }
            },
            "passenger_experience_kpis": {
                "baggage_delivery_first_bag_minutes": {
                    "current": 10,
                    "target": 8,
                    "improvement": "20%"
                },
                "baggage_delivery_last_bag_minutes": {
                    "current": 20,
                    "target": 15,
                    "improvement": "25%"
                },
                "tracking_information_accuracy_percent": {
                    "current": 80,
                    "target": 95,
                    "improvement": "18.8%"
                },
                "passenger_satisfaction_score": {
                    "current": 3.5,
                    "target": 4.2,
                    "improvement": "20%"
                }
            },
            "financial_kpis": {
                "operational_cost_per_bag_inr": {
                    "current": 80,
                    "target": 70,
                    "improvement": "12.5%"
                },
                "energy_consumption_per_bag_kwh": {
                    "current": 0.5,
                    "target": 0.45,
                    "improvement": "10%"
                },
                "maintenance_cost_reduction_percent": {
                    "current": 0,
                    "target": 15,
                    "improvement": "15%"
                },
                "staff_productivity_bags_per_hour": {
                    "current": 40,
                    "target": 50,
                    "improvement": "25%"
                }
            }
        }