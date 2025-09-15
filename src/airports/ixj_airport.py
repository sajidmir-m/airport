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


class IXJAirport:
    """Jammu Airport (IXJ) implementation."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = self._create_config()
        self.logger.info(f"Initialized {self.__class__.__name__} configuration")
        
    def _create_config(self) -> AirportConfig:
        """Create the configuration for Jammu Airport."""
        
        # Define terminals
        terminals = [
            TerminalInfo(
                terminal_id="T1",
                name="Terminal 1",
                num_check_in_counters=16,
                num_security_lanes=4,
                num_baggage_carousels=2,
                international=False,
                domestic=True,
                annual_passenger_capacity=1200000,
                peak_hour_capacity=600,
                airlines=["6E", "UK", "AI", "SG", "G8"],  # IndiGo, Vistara, Air India, SpiceJet, GoAir
                features={
                    "renovation_status": "Recently upgraded",
                    "connectivity": ["Road", "Taxi"],
                    "facilities": ["Food Court", "Retail", "Lounge"]
                }
            ),
            TerminalInfo(
                terminal_id="T2",
                name="Terminal 2",
                num_check_in_counters=8,
                num_security_lanes=2,
                num_baggage_carousels=1,
                international=True,
                domestic=False,
                annual_passenger_capacity=500000,
                peak_hour_capacity=300,
                airlines=["AI", "9W"],  # Air India, Jet Airways
                features={
                    "renovation_status": "Under construction",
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
                capacity_bags_per_hour=600,
                length_meters=50,
                num_devices=16,
                has_atrs=True,
                has_rfid=False,
                features={
                    "num_induction_points": 4,
                    "self_bag_drop": False,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T1-SCREEN",
                name="T1 Screening Area",
                terminal_id="T1",
                zone_type="screening",
                capacity_bags_per_hour=700,
                length_meters=40,
                num_devices=4,
                has_eds=True,
                has_rfid=False,
                features={
                    "eds_level": 3,
                    "redundancy": "N+1",
                    "recirculation_loops": 1,
                    "advanced_analytics": False
                }
            ),
            BHSZone(
                zone_id="T1-SORT",
                name="T1 Sortation Area",
                terminal_id="T1",
                zone_type="sortation",
                capacity_bags_per_hour=800,
                length_meters=60,
                num_devices=8,
                has_rfid=False,
                features={
                    "sorter_type": "Belt",
                    "num_destinations": 8,
                    "recirculation_capacity": 50,
                    "advanced_controls": False
                }
            ),
            BHSZone(
                zone_id="T1-MAKEUP",
                name="T1 Make-up Area",
                terminal_id="T1",
                zone_type="makeup",
                capacity_bags_per_hour=800,
                length_meters=50,
                num_devices=4,
                has_rfid=False,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 2
                }
            ),
            BHSZone(
                zone_id="T1-CLAIM",
                name="T1 Claim Area",
                terminal_id="T1",
                zone_type="claim",
                capacity_bags_per_hour=800,
                length_meters=60,
                num_devices=2,
                has_rfid=False,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 2,
                    "first_bag_notification": False
                }
            ),
            BHSZone(
                zone_id="T2-CHECK",
                name="T2 Check-in Area",
                terminal_id="T2",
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
                zone_id="T2-SCREEN",
                name="T2 Screening Area",
                terminal_id="T2",
                zone_type="screening",
                capacity_bags_per_hour=350,
                length_meters=25,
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
                zone_id="T2-SORT",
                name="T2 Sortation Area",
                terminal_id="T2",
                zone_type="sortation",
                capacity_bags_per_hour=400,
                length_meters=35,
                num_devices=4,
                has_rfid=False,
                features={
                    "sorter_type": "Belt",
                    "num_destinations": 4,
                    "recirculation_capacity": 20,
                    "advanced_controls": False
                }
            ),
            BHSZone(
                zone_id="T2-MAKEUP",
                name="T2 Make-up Area",
                terminal_id="T2",
                zone_type="makeup",
                capacity_bags_per_hour=400,
                length_meters=30,
                num_devices=2,
                has_rfid=False,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 1
                }
            ),
            BHSZone(
                zone_id="T2-CLAIM",
                name="T2 Claim Area",
                terminal_id="T2",
                zone_type="claim",
                capacity_bags_per_hour=400,
                length_meters=35,
                num_devices=1,
                has_rfid=False,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 1,
                    "first_bag_notification": False
                }
            ),
            BHSZone(
                zone_id="T1-T2-TRANSFER",
                name="T1-T2 Transfer Area",
                terminal_id="T1",
                zone_type="transfer",
                capacity_bags_per_hour=200,
                length_meters=100,
                num_devices=4,
                has_rfid=False,
                features={
                    "sorter_type": "Belt",
                    "customs_screening": True,
                    "security_screening": True
                }
            )
        ]
        
        # Define transfer routes
        transfer_routes = [
            TransferRoute(
                route_id="T1-T1-DOM-DOM",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-SORT"],
                distance_meters=50,
                typical_transit_time_minutes=8,
                requires_security=False,
                features={
                    "bottlenecks": [],
                    "automation_level": "Medium",
                    "transfer_type": "Domestic to Domestic"
                }
            ),
            TransferRoute(
                route_id="T1-T2-DOM-INT",
                origin_terminal="T1",
                destination_terminal="T2",
                via_zones=["T1-T2-TRANSFER", "T2-SORT"],
                distance_meters=150,
                typical_transit_time_minutes=20,
                requires_customs=True,
                requires_security=True,
                features={
                    "bottlenecks": ["Customs screening", "Manual handling"],
                    "automation_level": "Low",
                    "transfer_type": "Domestic to International"
                }
            ),
            TransferRoute(
                route_id="T2-T1-INT-DOM",
                origin_terminal="T2",
                destination_terminal="T1",
                via_zones=["T1-T2-TRANSFER", "T1-SORT"],
                distance_meters=150,
                typical_transit_time_minutes=25,
                requires_customs=True,
                requires_security=True,
                features={
                    "bottlenecks": ["Customs screening", "Manual handling"],
                    "automation_level": "Low",
                    "transfer_type": "International to Domestic"
                }
            )
        ]
        
        # Create airport configuration
        return AirportConfig(
            airport_code="IXJ",
            name="Jammu Airport",
            city="Jammu",
            country="India",
            terminals=terminals,
            bhs_zones=bhs_zones,
            transfer_routes=transfer_routes,
            annual_passenger_traffic=1500000,  # ~1.5 million passengers
            annual_baggage_volume=1200000,  # ~1.2 million bags
            peak_hour_flights=8,
            international_domestic_ratio=0.15,  # 15% international, 85% domestic
            transfer_percentage=10.0,  # 10% transfer passengers
            timezone="Asia/Kolkata",
            features={
                "airport_type": "Domestic with limited international",
                "runways": 1,
                "operating_hours": "6:00-22:00",
                "peak_seasons": ["Summer", "Winter", "Festival seasons"],
                "special_considerations": [
                    "Regional connectivity hub",
                    "Religious tourism destination",
                    "Military/defense traffic",
                    "Weather disruptions in winter"
                ],
                "modernization_status": "Partial modernization",
                "bhs_technology_level": "Medium",
                "sustainability_features": ["Energy-efficient lighting"]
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
            
        # Check for transfer bottlenecks
        transfer_zones = self.get_zones_by_type("transfer")
        if transfer_zones:
            bottlenecks.extend(transfer_zones)  # Transfer areas are often bottlenecks
            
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
        
        # Check screening areas
        for zone in self.get_zones_by_type("screening"):
            if zone.has_eds and "recirculation_loops" in zone.features and zone.features["recirculation_loops"] > 0:
                hotspots.append({
                    "zone_id": zone.zone_id,
                    "name": zone.name,
                    "risk_level": "Medium",
                    "reason": "EDS with recirculation loop",
                    "recommended_sensors": ["Photo eye", "Queue length", "Belt speed"]
                })
                
        # Check sortation areas
        for zone in self.get_zones_by_type("sortation"):
            hotspots.append({
                "zone_id": zone.zone_id,
                "name": zone.name,
                "risk_level": "Medium",
                "reason": "Belt sorter with multiple merge points",
                "recommended_sensors": ["Photo eye", "Motor current", "Belt speed"]
            })
                
        # Check transfer areas
        for zone in self.get_zones_by_type("transfer"):
            hotspots.append({
                "zone_id": zone.zone_id,
                "name": zone.name,
                "risk_level": "High",
                "reason": "Manual transfer handling with limited automation",
                "recommended_sensors": ["Photo eye", "Queue length", "Processing time"]
            })
                
        return hotspots
        
    def get_ai_implementation_plan(self) -> Dict[str, Any]:
        """Get an AI implementation plan specific to this airport."""
        return {
            "priority_use_cases": [
                {
                    "name": "Transfer Optimization",
                    "description": "Optimize inter-terminal transfers with predictive routing",
                    "target_zones": ["T1-T2-TRANSFER"],
                    "expected_benefit": "40% reduction in transfer misconnects",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["RFID readers", "Barcode scanners", "Queue length"]
                },
                {
                    "name": "Seasonal Demand Forecasting",
                    "description": "Predict baggage volumes during religious festivals and tourism peaks",
                    "target_zones": ["T1-CHECK", "T2-CHECK", "T1-SORT", "T2-SORT"],
                    "expected_benefit": "30% better resource allocation during peak periods",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Throughput counters", "Queue length"]
                },
                {
                    "name": "Basic Jam Prediction",
                    "description": "Implement jam prediction for sortation areas",
                    "target_zones": ["T1-SORT", "T2-SORT"],
                    "expected_benefit": "25% reduction in jam incidents",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Motor current", "Photo eye", "Belt speed"]
                },
                {
                    "name": "Weather Impact Prediction",
                    "description": "Predict system impacts from winter weather disruptions",
                    "target_zones": ["All zones"],
                    "expected_benefit": "20% better disruption management",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Weather data integration"]
                },
                {
                    "name": "Passenger Baggage Tracking",
                    "description": "Implement passenger-facing baggage tracking",
                    "target_zones": ["All zones"],
                    "expected_benefit": "35% increase in passenger satisfaction",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Barcode scanners", "RFID readers"]
                }
            ],
            "implementation_phases": [
                {
                    "phase": "1",
                    "duration_months": 2,
                    "focus": "Sensor deployment and data collection",
                    "deliverables": ["Barcode scanners", "RFID readers", "Data pipeline"]
                },
                {
                    "phase": "2",
                    "duration_months": 3,
                    "focus": "Model development and testing",
                    "deliverables": ["Transfer optimization model", "Seasonal demand model", "Jam prediction model"]
                },
                {
                    "phase": "3",
                    "duration_months": 2,
                    "focus": "Integration and deployment",
                    "deliverables": ["System integration", "Operator dashboards", "Passenger app"]
                },
                {
                    "phase": "4",
                    "duration_months": 1,
                    "focus": "Optimization and expansion",
                    "deliverables": ["Performance tuning", "Additional use cases", "ROI assessment"]
                }
            ],
            "key_stakeholders": [
                "Airports Authority of India",
                "IndiGo and Air India (Major Carriers)",
                "Bureau of Civil Aviation Security (BCAS)",
                "Customs and Immigration",
                "Military/Defense Authorities",
                "Tourism Department"
            ],
            "expected_outcomes": {
                "dwell_time_reduction": "20%",
                "jam_reduction": "25%",
                "transfer_success_improvement": "40%",
                "passenger_satisfaction_increase": "30%",
                "operational_cost_reduction": "15%"
            },
            "special_considerations": [
                "Integration with existing systems",
                "Seasonal traffic fluctuations",
                "Military/defense requirements",
                "Winter weather contingency planning",
                "Religious tourism peaks"
            ]
        }
        
    def get_kpi_targets(self) -> Dict[str, Any]:
        """Get KPI targets specific to this airport."""
        return {
            "operational_kpis": {
                "average_dwell_time_minutes": {
                    "current": 30,
                    "target": 22,
                    "improvement": "27%"
                },
                "jam_incidents_per_day": {
                    "current": 3,
                    "target": 1,
                    "improvement": "67%"
                },
                "mean_time_to_repair_minutes": {
                    "current": 30,
                    "target": 18,
                    "improvement": "40%"
                },
                "tag_read_rate_percent": {
                    "current": 94,
                    "target": 98,
                    "improvement": "4.3%"
                },
                "transfer_success_rate_percent": {
                    "current": 85,
                    "target": 97,
                    "improvement": "14.1%"
                },
                "mishandled_bags_per_1000": {
                    "current": 6,
                    "target": 2,
                    "improvement": "67%"
                },
                "peak_hour_throughput_bags": {
                    "current": 500,
                    "target": 700,
                    "improvement": "40%"
                },
                "weather_disruption_recovery_time_hours": {
                    "current": 6,
                    "target": 3,
                    "improvement": "50%"
                }
            },
            "passenger_experience_kpis": {
                "baggage_delivery_first_bag_minutes": {
                    "current": 12,
                    "target": 8,
                    "improvement": "33%"
                },
                "baggage_delivery_last_bag_minutes": {
                    "current": 25,
                    "target": 18,
                    "improvement": "28%"
                },
                "tracking_information_accuracy_percent": {
                    "current": 85,
                    "target": 97,
                    "improvement": "14.1%"
                },
                "passenger_satisfaction_score": {
                    "current": 3.7,
                    "target": 4.5,
                    "improvement": "22%"
                }
            },
            "financial_kpis": {
                "operational_cost_per_bag_inr": {
                    "current": 90,
                    "target": 75,
                    "improvement": "17%"
                },
                "energy_consumption_per_bag_kwh": {
                    "current": 0.55,
                    "target": 0.45,
                    "improvement": "18%"
                },
                "maintenance_cost_reduction_percent": {
                    "current": 0,
                    "target": 20,
                    "improvement": "20%"
                },
                "staff_productivity_bags_per_hour": {
                    "current": 45,
                    "target": 60,
                    "improvement": "33%"
                }
            },
            "transfer_kpis": {
                "inter_terminal_transfer_time_minutes": {
                    "current": 25,
                    "target": 15,
                    "improvement": "40%"
                },
                "transfer_visibility_percent": {
                    "current": 70,
                    "target": 95,
                    "improvement": "36%"
                },
                "tight_connection_success_rate_percent": {
                    "current": 80,
                    "target": 95,
                    "improvement": "19%"
                }
            }
        }