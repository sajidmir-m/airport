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


class SXRAirport:
    """Srinagar Airport (SXR) implementation."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = self._create_config()
        self.logger.info(f"Initialized {self.__class__.__name__} configuration")
        
    def _create_config(self) -> AirportConfig:
        """Create the configuration for Srinagar Airport."""
        
        # Define terminals
        terminals = [
            TerminalInfo(
                terminal_id="T1",
                name="Terminal 1",
                num_check_in_counters=24,
                num_security_lanes=6,
                num_baggage_carousels=3,
                international=True,
                domestic=True,
                annual_passenger_capacity=3000000,
                peak_hour_capacity=1200,
                airlines=["6E", "UK", "AI", "SG", "G8", "IX"],  # IndiGo, Vistara, Air India, SpiceJet, GoAir, Air India Express
                features={
                    "renovation_status": "Recently expanded",
                    "connectivity": ["Road", "Taxi", "Bus"],
                    "facilities": ["Food Court", "Retail", "Lounge", "Prayer Room", "Medical Facility"]
                }
            )
        ]
        
        # Define BHS zones
        bhs_zones = [
            BHSZone(
                zone_id="T1-CHECK-DOM",
                name="T1 Domestic Check-in Area",
                terminal_id="T1",
                zone_type="check-in",
                capacity_bags_per_hour=900,
                length_meters=70,
                num_devices=18,
                has_atrs=True,
                has_rfid=False,
                features={
                    "num_induction_points": 6,
                    "self_bag_drop": True,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T1-CHECK-INT",
                name="T1 International Check-in Area",
                terminal_id="T1",
                zone_type="check-in",
                capacity_bags_per_hour=400,
                length_meters=40,
                num_devices=6,
                has_atrs=True,
                has_rfid=False,
                features={
                    "num_induction_points": 2,
                    "self_bag_drop": False,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T1-SCREEN-DOM",
                name="T1 Domestic Screening Area",
                terminal_id="T1",
                zone_type="screening",
                capacity_bags_per_hour=1000,
                length_meters=50,
                num_devices=4,
                has_eds=True,
                has_rfid=False,
                features={
                    "eds_level": 3,
                    "redundancy": "N+1",
                    "recirculation_loops": 1,
                    "advanced_analytics": True
                }
            ),
            BHSZone(
                zone_id="T1-SCREEN-INT",
                name="T1 International Screening Area",
                terminal_id="T1",
                zone_type="screening",
                capacity_bags_per_hour=500,
                length_meters=40,
                num_devices=2,
                has_eds=True,
                has_rfid=False,
                features={
                    "eds_level": 4,
                    "redundancy": "N+1",
                    "recirculation_loops": 1,
                    "advanced_analytics": True
                }
            ),
            BHSZone(
                zone_id="T1-SORT",
                name="T1 Sortation Area",
                terminal_id="T1",
                zone_type="sortation",
                capacity_bags_per_hour=1200,
                length_meters=80,
                num_devices=12,
                has_rfid=True,
                features={
                    "sorter_type": "Tilt-tray",
                    "num_destinations": 12,
                    "recirculation_capacity": 100,
                    "advanced_controls": True
                }
            ),
            BHSZone(
                zone_id="T1-MAKEUP-DOM",
                name="T1 Domestic Make-up Area",
                terminal_id="T1",
                zone_type="makeup",
                capacity_bags_per_hour=900,
                length_meters=60,
                num_devices=6,
                has_rfid=True,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 3
                }
            ),
            BHSZone(
                zone_id="T1-MAKEUP-INT",
                name="T1 International Make-up Area",
                terminal_id="T1",
                zone_type="makeup",
                capacity_bags_per_hour=400,
                length_meters=40,
                num_devices=2,
                has_rfid=True,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 1
                }
            ),
            BHSZone(
                zone_id="T1-CLAIM-DOM",
                name="T1 Domestic Claim Area",
                terminal_id="T1",
                zone_type="claim",
                capacity_bags_per_hour=1000,
                length_meters=70,
                num_devices=2,
                has_rfid=False,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 4,
                    "first_bag_notification": True
                }
            ),
            BHSZone(
                zone_id="T1-CLAIM-INT",
                name="T1 International Claim Area",
                terminal_id="T1",
                zone_type="claim",
                capacity_bags_per_hour=500,
                length_meters=50,
                num_devices=1,
                has_rfid=False,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 2,
                    "first_bag_notification": True
                }
            ),
            BHSZone(
                zone_id="T1-EBS",
                name="T1 Early Bag Storage",
                terminal_id="T1",
                zone_type="ebs",
                capacity_bags_per_hour=300,
                length_meters=40,
                num_devices=1,
                has_ebs=True,
                has_rfid=True,
                features={
                    "storage_capacity": 200,
                    "retrieval_time_seconds": 60,
                    "automation_level": "Medium"
                }
            ),
            BHSZone(
                zone_id="T1-TRANSFER",
                name="T1 Transfer Area",
                terminal_id="T1",
                zone_type="transfer",
                capacity_bags_per_hour=300,
                length_meters=30,
                num_devices=2,
                has_rfid=True,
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
                distance_meters=60,
                typical_transit_time_minutes=10,
                requires_security=False,
                features={
                    "bottlenecks": [],
                    "automation_level": "High",
                    "transfer_type": "Domestic to Domestic"
                }
            ),
            TransferRoute(
                route_id="T1-T1-DOM-INT",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-TRANSFER", "T1-SORT"],
                distance_meters=90,
                typical_transit_time_minutes=15,
                requires_customs=True,
                requires_security=True,
                features={
                    "bottlenecks": ["Customs screening"],
                    "automation_level": "Medium",
                    "transfer_type": "Domestic to International"
                }
            ),
            TransferRoute(
                route_id="T1-T1-INT-DOM",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-TRANSFER", "T1-SORT"],
                distance_meters=90,
                typical_transit_time_minutes=20,
                requires_customs=True,
                requires_security=True,
                features={
                    "bottlenecks": ["Customs screening", "Security screening"],
                    "automation_level": "Medium",
                    "transfer_type": "International to Domestic"
                }
            ),
            TransferRoute(
                route_id="T1-T1-INT-INT",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-TRANSFER", "T1-SORT"],
                distance_meters=70,
                typical_transit_time_minutes=12,
                requires_security=True,
                features={
                    "bottlenecks": ["Security screening"],
                    "automation_level": "Medium",
                    "transfer_type": "International to International"
                }
            )
        ]
        
        # Create airport configuration
        return AirportConfig(
            airport_code="SXR",
            name="Sheikh ul-Alam International Airport",
            city="Srinagar",
            country="India",
            terminals=terminals,
            bhs_zones=bhs_zones,
            transfer_routes=transfer_routes,
            annual_passenger_traffic=2800000,  # ~2.8 million passengers
            annual_baggage_volume=2200000,  # ~2.2 million bags
            peak_hour_flights=12,
            international_domestic_ratio=0.25,  # 25% international, 75% domestic
            transfer_percentage=15.0,  # 15% transfer passengers
            timezone="Asia/Kolkata",
            features={
                "airport_type": "International and Domestic",
                "runways": 1,
                "operating_hours": "6:00-20:00",
                "peak_seasons": ["Summer", "Spring", "Autumn"],
                "special_considerations": [
                    "High-altitude airport (1,655 m / 5,429 ft)",
                    "Weather disruptions (snow in winter)",
                    "Tourism destination",
                    "Security considerations",
                    "Military/defense traffic"
                ],
                "modernization_status": "Recently upgraded",
                "bhs_technology_level": "Medium-High",
                "sustainability_features": [
                    "Energy-efficient lighting",
                    "Solar power supplementation",
                    "Water recycling"
                ]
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
            if zone.features.get("sorter_type") == "Tilt-tray":
                hotspots.append({
                    "zone_id": zone.zone_id,
                    "name": zone.name,
                    "risk_level": "Medium",
                    "reason": "Tilt-tray sorter with high throughput",
                    "recommended_sensors": ["Photo eye", "Motor current", "Tilt mechanism sensors"]
                })
            else:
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
                "reason": "Transfer handling with customs and security screening",
                "recommended_sensors": ["Photo eye", "Queue length", "Processing time"]
            })
                
        # Check high-altitude specific issues
        hotspots.append({
            "zone_id": "ALL",
            "name": "All motorized equipment",
            "risk_level": "Medium",
            "reason": "High-altitude operation affects motor performance",
            "recommended_sensors": ["Motor temperature", "Motor current", "Operational hours"]
        })
                
        return hotspots
        
    def get_ai_implementation_plan(self) -> Dict[str, Any]:
        """Get an AI implementation plan specific to this airport."""
        return {
            "priority_use_cases": [
                {
                    "name": "Weather Impact Prediction",
                    "description": "Predict system impacts from winter weather disruptions and high-altitude conditions",
                    "target_zones": ["All zones"],
                    "expected_benefit": "40% better disruption management",
                    "implementation_complexity": "High",
                    "required_sensors": ["Weather data integration", "Temperature sensors", "Motor performance"]
                },
                {
                    "name": "Tourism Seasonal Demand Forecasting",
                    "description": "Predict baggage volumes during tourism peaks (spring, summer, autumn)",
                    "target_zones": ["T1-CHECK-DOM", "T1-CHECK-INT", "T1-SORT"],
                    "expected_benefit": "35% better resource allocation during peak periods",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Throughput counters", "Queue length"]
                },
                {
                    "name": "International-Domestic Transfer Optimization",
                    "description": "Optimize transfers between international and domestic flights",
                    "target_zones": ["T1-TRANSFER"],
                    "expected_benefit": "45% reduction in transfer misconnects",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["RFID readers", "Barcode scanners", "Queue length"]
                },
                {
                    "name": "Advanced Jam Prediction",
                    "description": "Implement jam prediction for tilt-tray sorter and screening areas",
                    "target_zones": ["T1-SORT", "T1-SCREEN-DOM", "T1-SCREEN-INT"],
                    "expected_benefit": "35% reduction in jam incidents",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Motor current", "Photo eye", "Belt speed", "Tilt mechanism sensors"]
                },
                {
                    "name": "High-Altitude Equipment Optimization",
                    "description": "Optimize equipment performance for high-altitude operation",
                    "target_zones": ["All motorized zones"],
                    "expected_benefit": "25% reduction in equipment failures",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Motor temperature", "Motor current", "Operational hours"]
                },
                {
                    "name": "Enhanced Passenger Baggage Tracking",
                    "description": "Implement comprehensive passenger-facing baggage tracking",
                    "target_zones": ["All zones"],
                    "expected_benefit": "40% increase in passenger satisfaction",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Barcode scanners", "RFID readers"]
                }
            ],
            "implementation_phases": [
                {
                    "phase": "1",
                    "duration_months": 2,
                    "focus": "Sensor deployment and data collection",
                    "deliverables": ["RFID readers", "Weather data integration", "Motor sensors", "Data pipeline"]
                },
                {
                    "phase": "2",
                    "duration_months": 3,
                    "focus": "Model development and testing",
                    "deliverables": ["Weather impact model", "Tourism demand model", "Transfer optimization model", "Jam prediction model"]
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
                "Major Carriers (IndiGo, Air India, Vistara)",
                "Bureau of Civil Aviation Security (BCAS)",
                "Customs and Immigration",
                "Military/Defense Authorities",
                "Tourism Department",
                "Local Government"
            ],
            "expected_outcomes": {
                "dwell_time_reduction": "25%",
                "jam_reduction": "35%",
                "transfer_success_improvement": "45%",
                "passenger_satisfaction_increase": "40%",
                "operational_cost_reduction": "20%",
                "weather_disruption_recovery": "50% faster"
            },
            "special_considerations": [
                "High-altitude equipment optimization",
                "Winter weather contingency planning",
                "Tourism seasonal peaks",
                "Security requirements",
                "Military/defense coordination",
                "International-domestic transfer optimization"
            ]
        }
        
    def get_kpi_targets(self) -> Dict[str, Any]:
        """Get KPI targets specific to this airport."""
        return {
            "operational_kpis": {
                "average_dwell_time_minutes": {
                    "current": 25,
                    "target": 18,
                    "improvement": "28%"
                },
                "jam_incidents_per_day": {
                    "current": 4,
                    "target": 1,
                    "improvement": "75%"
                },
                "mean_time_to_repair_minutes": {
                    "current": 25,
                    "target": 15,
                    "improvement": "40%"
                },
                "tag_read_rate_percent": {
                    "current": 95,
                    "target": 99,
                    "improvement": "4.2%"
                },
                "transfer_success_rate_percent": {
                    "current": 88,
                    "target": 98,
                    "improvement": "11.4%"
                },
                "mishandled_bags_per_1000": {
                    "current": 5,
                    "target": 1.5,
                    "improvement": "70%"
                },
                "peak_hour_throughput_bags": {
                    "current": 800,
                    "target": 1200,
                    "improvement": "50%"
                },
                "weather_disruption_recovery_time_hours": {
                    "current": 8,
                    "target": 4,
                    "improvement": "50%"
                }
            },
            "passenger_experience_kpis": {
                "baggage_delivery_first_bag_minutes": {
                    "current": 10,
                    "target": 7,
                    "improvement": "30%"
                },
                "baggage_delivery_last_bag_minutes": {
                    "current": 22,
                    "target": 16,
                    "improvement": "27%"
                },
                "tracking_information_accuracy_percent": {
                    "current": 90,
                    "target": 98,
                    "improvement": "8.9%"
                },
                "passenger_satisfaction_score": {
                    "current": 3.8,
                    "target": 4.6,
                    "improvement": "21%"
                }
            },
            "financial_kpis": {
                "operational_cost_per_bag_inr": {
                    "current": 85,
                    "target": 68,
                    "improvement": "20%"
                },
                "energy_consumption_per_bag_kwh": {
                    "current": 0.5,
                    "target": 0.38,
                    "improvement": "24%"
                },
                "maintenance_cost_reduction_percent": {
                    "current": 0,
                    "target": 25,
                    "improvement": "25%"
                },
                "staff_productivity_bags_per_hour": {
                    "current": 50,
                    "target": 70,
                    "improvement": "40%"
                }
            },
            "sustainability_kpis": {
                "carbon_emissions_reduction_percent": {
                    "current": 0,
                    "target": 20,
                    "improvement": "20%"
                },
                "renewable_energy_usage_percent": {
                    "current": 10,
                    "target": 30,
                    "improvement": "200%"
                },
                "water_recycling_percent": {
                    "current": 15,
                    "target": 40,
                    "improvement": "167%"
                }
            },
            "transfer_kpis": {
                "inter_terminal_transfer_time_minutes": {
                    "current": 20,
                    "target": 12,
                    "improvement": "40%"
                },
                "transfer_visibility_percent": {
                    "current": 80,
                    "target": 98,
                    "improvement": "22.5%"
                },
                "tight_connection_success_rate_percent": {
                    "current": 85,
                    "target": 97,
                    "improvement": "14.1%"
                },
                "international_domestic_transfer_success_percent": {
                    "current": 82,
                    "target": 96,
                    "improvement": "17.1%"
                }
            },
            "high_altitude_specific_kpis": {
                "equipment_failure_rate_reduction_percent": {
                    "current": 0,
                    "target": 30,
                    "improvement": "30%"
                },
                "motor_efficiency_improvement_percent": {
                    "current": 0,
                    "target": 15,
                    "improvement": "15%"
                },
                "cold_weather_performance_incidents_per_month": {
                    "current": 6,
                    "target": 1,
                    "improvement": "83%"
                }
            }
        }