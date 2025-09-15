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


class GOXAirport:
    """Goa Manohar International Airport (GOX) implementation."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = self._create_config()
        self.logger.info(f"Initialized {self.__class__.__name__} configuration")
        
    def _create_config(self) -> AirportConfig:
        """Create the configuration for Goa Airport."""
        
        # Define terminals
        terminals = [
            TerminalInfo(
                terminal_id="T1",
                name="Terminal 1",
                num_check_in_counters=75,
                num_security_lanes=8,
                num_baggage_carousels=5,
                international=True,
                domestic=True,
                annual_passenger_capacity=8500000,
                peak_hour_capacity=2800,
                airlines=["6E", "UK", "AI", "SG", "G8", "EK", "QR", "BA"],  # IndiGo, Vistara, Air India, SpiceJet, GoAir, Emirates, Qatar, British Airways
                features={
                    "renovation_status": "New terminal",
                    "connectivity": ["Road", "Taxi"],
                    "facilities": ["Food Court", "Retail", "Lounges", "Duty Free"]
                }
            )
        ]
        
        # Define BHS zones
        bhs_zones = [
            BHSZone(
                zone_id="T1-CHECK-INT",
                name="T1 International Check-in Area",
                terminal_id="T1",
                zone_type="check-in",
                capacity_bags_per_hour=1200,
                length_meters=120,
                num_devices=30,
                has_atrs=True,
                has_rfid=True,
                features={
                    "num_induction_points": 5,
                    "self_bag_drop": True,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T1-CHECK-DOM",
                name="T1 Domestic Check-in Area",
                terminal_id="T1",
                zone_type="check-in",
                capacity_bags_per_hour=1800,
                length_meters=150,
                num_devices=45,
                has_atrs=True,
                has_rfid=True,
                features={
                    "num_induction_points": 8,
                    "self_bag_drop": True,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T1-SCREEN",
                name="T1 Screening Area",
                terminal_id="T1",
                zone_type="screening",
                capacity_bags_per_hour=3200,
                length_meters=100,
                num_devices=10,
                has_eds=True,
                has_rfid=True,
                features={
                    "eds_level": 4,
                    "redundancy": "N+1",
                    "recirculation_loops": 2,
                    "advanced_analytics": True
                }
            ),
            BHSZone(
                zone_id="T1-EBS",
                name="T1 Early Bag Storage",
                terminal_id="T1",
                zone_type="storage",
                capacity_bags_per_hour=800,
                length_meters=80,
                num_devices=1,
                has_ebs=True,
                has_rfid=True,
                features={
                    "storage_capacity": 600,
                    "retrieval_time_seconds": 90,
                    "storage_type": "Racking",
                    "automated_retrieval": True
                }
            ),
            BHSZone(
                zone_id="T1-SORT",
                name="T1 Sortation Area",
                terminal_id="T1",
                zone_type="sortation",
                capacity_bags_per_hour=3500,
                length_meters=200,
                num_devices=25,
                has_rfid=True,
                features={
                    "sorter_type": "Tilt-tray",
                    "num_destinations": 20,
                    "recirculation_capacity": 150,
                    "advanced_controls": True
                }
            ),
            BHSZone(
                zone_id="T1-MAKEUP-INT",
                name="T1 International Make-up Area",
                terminal_id="T1",
                zone_type="makeup",
                capacity_bags_per_hour=1500,
                length_meters=100,
                num_devices=10,
                has_rfid=True,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 4,
                    "uld_handling": True
                }
            ),
            BHSZone(
                zone_id="T1-MAKEUP-DOM",
                name="T1 Domestic Make-up Area",
                terminal_id="T1",
                zone_type="makeup",
                capacity_bags_per_hour=2000,
                length_meters=120,
                num_devices=12,
                has_rfid=True,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 6
                }
            ),
            BHSZone(
                zone_id="T1-CLAIM-INT",
                name="T1 International Claim Area",
                terminal_id="T1",
                zone_type="claim",
                capacity_bags_per_hour=1500,
                length_meters=90,
                num_devices=2,
                has_rfid=True,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 4,
                    "customs_adjacent": True,
                    "first_bag_notification": True
                }
            ),
            BHSZone(
                zone_id="T1-CLAIM-DOM",
                name="T1 Domestic Claim Area",
                terminal_id="T1",
                zone_type="claim",
                capacity_bags_per_hour=2000,
                length_meters=120,
                num_devices=3,
                has_rfid=True,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 6,
                    "first_bag_notification": True
                }
            ),
            BHSZone(
                zone_id="T1-TRANSFER",
                name="T1 Transfer Area",
                terminal_id="T1",
                zone_type="transfer",
                capacity_bags_per_hour=800,
                length_meters=60,
                num_devices=8,
                has_rfid=True,
                features={
                    "sorter_type": "Belt",
                    "customs_screening": True,
                    "security_screening": True,
                    "priority_handling": True
                }
            )
        ]
        
        # Define transfer routes
        transfer_routes = [
            TransferRoute(
                route_id="T1-T1-INT-DOM",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-TRANSFER", "T1-SORT"],
                distance_meters=150,
                typical_transit_time_minutes=15,
                requires_customs=True,
                requires_security=True,
                features={
                    "bottlenecks": ["Customs screening"],
                    "automation_level": "High",
                    "transfer_type": "International to Domestic"
                }
            ),
            TransferRoute(
                route_id="T1-T1-DOM-INT",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-TRANSFER", "T1-SORT"],
                distance_meters=140,
                typical_transit_time_minutes=12,
                requires_security=True,
                features={
                    "bottlenecks": ["Security screening"],
                    "automation_level": "High",
                    "transfer_type": "Domestic to International"
                }
            ),
            TransferRoute(
                route_id="T1-T1-INT-INT",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-TRANSFER", "T1-SORT"],
                distance_meters=120,
                typical_transit_time_minutes=10,
                requires_security=False,
                features={
                    "bottlenecks": [],
                    "automation_level": "High",
                    "transfer_type": "International to International"
                }
            ),
            TransferRoute(
                route_id="T1-T1-DOM-DOM",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-TRANSFER", "T1-SORT"],
                distance_meters=100,
                typical_transit_time_minutes=8,
                requires_security=False,
                features={
                    "bottlenecks": [],
                    "automation_level": "High",
                    "transfer_type": "Domestic to Domestic"
                }
            )
        ]
        
        # Create airport configuration
        return AirportConfig(
            airport_code="GOX",
            name="Manohar International Airport",
            city="Goa",
            country="India",
            terminals=terminals,
            bhs_zones=bhs_zones,
            transfer_routes=transfer_routes,
            annual_passenger_traffic=8000000,  # ~8 million passengers
            annual_baggage_volume=6000000,  # ~6 million bags
            peak_hour_flights=20,
            international_domestic_ratio=0.30,  # 30% international, 70% domestic
            transfer_percentage=8.0,  # 8% transfer passengers
            timezone="Asia/Kolkata",
            features={
                "airport_type": "International",
                "runways": 1,
                "operating_hours": "24/7",
                "peak_seasons": ["Winter", "Summer", "Monsoon Break"],
                "special_considerations": [
                    "Tourist destination with seasonal peaks",
                    "Heavy rainfall during monsoon",
                    "Charter flight operations"
                ],
                "modernization_status": "New airport",
                "bhs_technology_level": "High",
                "sustainability_features": ["Solar power", "Water recycling", "Energy-efficient BHS"]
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
        
        # Check merge points in sortation
        for zone in self.get_zones_by_type("sortation"):
            if zone.capacity_bags_per_hour > 3000:  # High-capacity sorters have more merge points
                hotspots.append({
                    "zone_id": zone.zone_id,
                    "name": zone.name,
                    "risk_level": "Medium",
                    "reason": "High-capacity sorter with multiple merge points",
                    "recommended_sensors": ["Photo eye", "Motor current", "Vibration"]
                })
                
        # Check screening areas
        for zone in self.get_zones_by_type("screening"):
            if zone.has_eds and "recirculation_loops" in zone.features and zone.features["recirculation_loops"] > 1:
                hotspots.append({
                    "zone_id": zone.zone_id,
                    "name": zone.name,
                    "risk_level": "Medium",
                    "reason": "Multiple recirculation loops in EDS area",
                    "recommended_sensors": ["Photo eye", "Belt speed", "Queue length"]
                })
                
        # Check transfer areas
        for zone in self.get_zones_by_type("transfer"):
            hotspots.append({
                "zone_id": zone.zone_id,
                "name": zone.name,
                "risk_level": "Low",
                "reason": "Transfer area with multiple input/output lines",
                "recommended_sensors": ["Photo eye", "RFID reader", "Queue length"]
            })
                
        return hotspots
        
    def get_ai_implementation_plan(self) -> Dict[str, Any]:
        """Get an AI implementation plan specific to this airport."""
        return {
            "priority_use_cases": [
                {
                    "name": "Seasonal Demand Forecasting",
                    "description": "Implement predictive analytics for tourist season peaks",
                    "target_zones": ["T1-CHECK-INT", "T1-CHECK-DOM", "T1-SORT"],
                    "expected_benefit": "25% better resource allocation during peak seasons",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Queue length", "Processing time", "Throughput counters"]
                },
                {
                    "name": "EBS Optimization",
                    "description": "Optimize Early Bag Storage retrieval sequencing",
                    "target_zones": ["T1-EBS"],
                    "expected_benefit": "35% reduction in peak makeup congestion",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["RFID", "Storage/retrieval timestamps"]
                },
                {
                    "name": "Charter Flight Handling Optimization",
                    "description": "Optimize baggage handling for charter flights with large groups",
                    "target_zones": ["T1-CHECK-INT", "T1-SORT", "T1-MAKEUP-INT"],
                    "expected_benefit": "40% reduction in processing time for charter flights",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Queue length", "Processing time", "Group identification"]
                },
                {
                    "name": "Jam Prediction for Sortation",
                    "description": "Implement jam prediction for the tilt-tray sorter",
                    "target_zones": ["T1-SORT"],
                    "expected_benefit": "30% reduction in sorter downtime",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Motor current", "Vibration", "Photo eye", "Belt speed"]
                },
                {
                    "name": "Passenger-facing Baggage Tracking",
                    "description": "Implement real-time baggage tracking for passengers",
                    "target_zones": ["All zones"],
                    "expected_benefit": "30% increase in passenger satisfaction",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["RFID", "Barcode readers", "Photo eye"]
                }
            ],
            "implementation_phases": [
                {
                    "phase": "1",
                    "duration_months": 2,
                    "focus": "Sensor deployment and data collection",
                    "deliverables": ["Sensor network", "Data pipeline", "Baseline KPIs"]
                },
                {
                    "phase": "2",
                    "duration_months": 3,
                    "focus": "Model development and testing",
                    "deliverables": ["Seasonal demand model", "EBS optimization model", "Charter handling model"]
                },
                {
                    "phase": "3",
                    "duration_months": 2,
                    "focus": "Integration and deployment",
                    "deliverables": ["System integration", "Operator dashboards", "Passenger app integration"]
                },
                {
                    "phase": "4",
                    "duration_months": 1,
                    "focus": "Optimization and expansion",
                    "deliverables": ["Performance tuning", "Additional use cases", "ROI assessment"]
                }
            ],
            "key_stakeholders": [
                "GMR Goa International Airport Limited",
                "IndiGo and Air India (Major Carriers)",
                "Bureau of Civil Aviation Security (BCAS)",
                "Customs and Immigration",
                "Charter Operators",
                "Tourism Department"
            ],
            "expected_outcomes": {
                "dwell_time_reduction": "25%",
                "jam_reduction": "30%",
                "transfer_success_improvement": "20%",
                "passenger_satisfaction_increase": "30%",
                "operational_cost_reduction": "15%"
            },
            "special_considerations": [
                "Integration with new terminal systems",
                "Seasonal traffic fluctuations",
                "Charter flight handling",
                "Monsoon contingency planning"
            ]
        }
        
    def get_kpi_targets(self) -> Dict[str, Any]:
        """Get KPI targets specific to this airport."""
        return {
            "operational_kpis": {
                "average_dwell_time_minutes": {
                    "current": 35,
                    "target": 25,
                    "improvement": "29%"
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
                    "target": 99.5,
                    "improvement": "4.7%"
                },
                "transfer_success_rate_percent": {
                    "current": 90,
                    "target": 98,
                    "improvement": "8.9%"
                },
                "mishandled_bags_per_1000": {
                    "current": 4,
                    "target": 1,
                    "improvement": "75%"
                },
                "peak_hour_throughput_bags": {
                    "current": 2500,
                    "target": 3500,
                    "improvement": "40%"
                },
                "charter_flight_processing_time_minutes": {
                    "current": 60,
                    "target": 35,
                    "improvement": "42%"
                }
            },
            "passenger_experience_kpis": {
                "baggage_delivery_first_bag_minutes": {
                    "current": 15,
                    "target": 10,
                    "improvement": "33%"
                },
                "baggage_delivery_last_bag_minutes": {
                    "current": 30,
                    "target": 20,
                    "improvement": "33%"
                },
                "tracking_information_accuracy_percent": {
                    "current": 85,
                    "target": 99,
                    "improvement": "16.5%"
                },
                "passenger_satisfaction_score": {
                    "current": 3.9,
                    "target": 4.7,
                    "improvement": "21%"
                }
            },
            "financial_kpis": {
                "operational_cost_per_bag_inr": {
                    "current": 100,
                    "target": 80,
                    "improvement": "20%"
                },
                "energy_consumption_per_bag_kwh": {
                    "current": 0.6,
                    "target": 0.45,
                    "improvement": "25%"
                },
                "maintenance_cost_reduction_percent": {
                    "current": 0,
                    "target": 30,
                    "improvement": "30%"
                },
                "staff_productivity_bags_per_hour": {
                    "current": 50,
                    "target": 70,
                    "improvement": "40%"
                }
            },
            "sustainability_kpis": {
                "carbon_footprint_reduction_percent": {
                    "current": 0,
                    "target": 20,
                    "improvement": "20%"
                },
                "energy_efficiency_improvement_percent": {
                    "current": 0,
                    "target": 25,
                    "improvement": "25%"
                }
            },
            "seasonal_kpis": {
                "peak_season_handling_efficiency_percent": {
                    "current": 75,
                    "target": 95,
                    "improvement": "27%"
                },
                "charter_flight_baggage_delivery_success_percent": {
                    "current": 85,
                    "target": 98,
                    "improvement": "15%"
                }
            }
        }