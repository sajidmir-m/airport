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


class DELAirport:
    """Delhi Indira Gandhi International Airport (DEL) implementation."""
    
    def __init__(self):
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config = self._create_config()
        self.logger.info(f"Initialized {self.__class__.__name__} configuration")
        
    def _create_config(self) -> AirportConfig:
        """Create the configuration for Delhi Airport."""
        
        # Define terminals
        terminals = [
            TerminalInfo(
                terminal_id="T1",
                name="Terminal 1",
                num_check_in_counters=72,
                num_security_lanes=10,
                num_baggage_carousels=8,
                international=False,
                domestic=True,
                annual_passenger_capacity=20000000,
                peak_hour_capacity=4000,
                airlines=["6E", "G8", "SG"],  # IndiGo, GoAir, SpiceJet
                features={
                    "renovation_status": "Ongoing expansion",
                    "connectivity": ["Metro", "Road"],
                    "facilities": ["Food Court", "Retail", "Lounges"]
                }
            ),
            TerminalInfo(
                terminal_id="T2",
                name="Terminal 2",
                num_check_in_counters=36,
                num_security_lanes=6,
                num_baggage_carousels=4,
                international=False,
                domestic=True,
                annual_passenger_capacity=15000000,
                peak_hour_capacity=3000,
                airlines=["6E", "G8", "SG", "I5"],  # IndiGo, GoAir, SpiceJet, AirAsia India
                features={
                    "renovation_status": "Operational",
                    "connectivity": ["Metro", "Road"],
                    "facilities": ["Food Court", "Retail"]
                }
            ),
            TerminalInfo(
                terminal_id="T3",
                name="Terminal 3",
                num_check_in_counters=168,
                num_security_lanes=20,
                num_baggage_carousels=14,
                international=True,
                domestic=True,
                annual_passenger_capacity=40000000,
                peak_hour_capacity=8000,
                airlines=["AI", "UK", "9W", "LH", "BA", "EK", "QR", "EY", "TG", "SQ"],  # Air India, Vistara, Jet Airways, Lufthansa, British Airways, Emirates, Qatar, Etihad, Thai, Singapore
                features={
                    "renovation_status": "Fully operational",
                    "connectivity": ["Metro", "Road", "Airport Express Line"],
                    "facilities": ["Duty Free", "Lounges", "Food Court", "Retail", "Transit Hotel", "Spa"]
                }
            )
        ]
        
        # Define BHS zones
        bhs_zones = [
            # Terminal 1 zones
            BHSZone(
                zone_id="T1-CHECK",
                name="T1 Check-in Area",
                terminal_id="T1",
                zone_type="check-in",
                capacity_bags_per_hour=3000,
                length_meters=150,
                num_devices=80,
                has_atrs=True,
                features={
                    "num_induction_points": 10,
                    "self_bag_drop": True,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T1-SCREEN",
                name="T1 Screening Area",
                terminal_id="T1",
                zone_type="screening",
                capacity_bags_per_hour=3500,
                length_meters=100,
                num_devices=12,
                has_eds=True,
                features={
                    "eds_level": 3,
                    "redundancy": "N+1",
                    "recirculation_loops": 2
                }
            ),
            BHSZone(
                zone_id="T1-SORT",
                name="T1 Sortation Area",
                terminal_id="T1",
                zone_type="sortation",
                capacity_bags_per_hour=4000,
                length_meters=200,
                num_devices=30,
                features={
                    "sorter_type": "Tilt-tray",
                    "num_destinations": 24,
                    "recirculation_capacity": 200
                }
            ),
            BHSZone(
                zone_id="T1-MAKEUP",
                name="T1 Make-up Area",
                terminal_id="T1",
                zone_type="makeup",
                capacity_bags_per_hour=4000,
                length_meters=180,
                num_devices=24,
                features={
                    "carousel_type": "Flat",
                    "lateral_devices": 8
                }
            ),
            BHSZone(
                zone_id="T1-CLAIM",
                name="T1 Claim Area",
                terminal_id="T1",
                zone_type="claim",
                capacity_bags_per_hour=4500,
                length_meters=160,
                num_devices=8,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 16
                }
            ),
            
            # Terminal 2 zones
            BHSZone(
                zone_id="T2-CHECK",
                name="T2 Check-in Area",
                terminal_id="T2",
                zone_type="check-in",
                capacity_bags_per_hour=2000,
                length_meters=100,
                num_devices=40,
                has_atrs=True,
                features={
                    "num_induction_points": 6,
                    "self_bag_drop": True,
                    "conveyor_speed_m_s": 0.5
                }
            ),
            BHSZone(
                zone_id="T2-SCREEN",
                name="T2 Screening Area",
                terminal_id="T2",
                zone_type="screening",
                capacity_bags_per_hour=2200,
                length_meters=80,
                num_devices=8,
                has_eds=True,
                features={
                    "eds_level": 3,
                    "redundancy": "N+1",
                    "recirculation_loops": 1
                }
            ),
            BHSZone(
                zone_id="T2-SORT",
                name="T2 Sortation Area",
                terminal_id="T2",
                zone_type="sortation",
                capacity_bags_per_hour=2500,
                length_meters=120,
                num_devices=20,
                features={
                    "sorter_type": "Belt",
                    "num_destinations": 16,
                    "recirculation_capacity": 100
                }
            ),
            BHSZone(
                zone_id="T2-MAKEUP",
                name="T2 Make-up Area",
                terminal_id="T2",
                zone_type="makeup",
                capacity_bags_per_hour=2500,
                length_meters=100,
                num_devices=16,
                features={
                    "carousel_type": "Flat",
                    "lateral_devices": 4
                }
            ),
            BHSZone(
                zone_id="T2-CLAIM",
                name="T2 Claim Area",
                terminal_id="T2",
                zone_type="claim",
                capacity_bags_per_hour=3000,
                length_meters=120,
                num_devices=4,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 8
                }
            ),
            
            # Terminal 3 zones
            BHSZone(
                zone_id="T3-CHECK-INT",
                name="T3 International Check-in Area",
                terminal_id="T3",
                zone_type="check-in",
                capacity_bags_per_hour=5000,
                length_meters=300,
                num_devices=100,
                has_atrs=True,
                features={
                    "num_induction_points": 16,
                    "self_bag_drop": True,
                    "conveyor_speed_m_s": 0.6
                }
            ),
            BHSZone(
                zone_id="T3-CHECK-DOM",
                name="T3 Domestic Check-in Area",
                terminal_id="T3",
                zone_type="check-in",
                capacity_bags_per_hour=4000,
                length_meters=250,
                num_devices=80,
                has_atrs=True,
                features={
                    "num_induction_points": 12,
                    "self_bag_drop": True,
                    "conveyor_speed_m_s": 0.6
                }
            ),
            BHSZone(
                zone_id="T3-SCREEN",
                name="T3 Screening Area",
                terminal_id="T3",
                zone_type="screening",
                capacity_bags_per_hour=10000,
                length_meters=200,
                num_devices=24,
                has_eds=True,
                features={
                    "eds_level": 5,
                    "redundancy": "N+2",
                    "recirculation_loops": 3
                }
            ),
            BHSZone(
                zone_id="T3-EBS",
                name="T3 Early Bag Storage",
                terminal_id="T3",
                zone_type="storage",
                capacity_bags_per_hour=3000,
                length_meters=150,
                num_devices=1,
                has_ebs=True,
                has_rfid=True,
                features={
                    "storage_capacity": 2000,
                    "retrieval_time_seconds": 120,
                    "storage_type": "Racking"
                }
            ),
            BHSZone(
                zone_id="T3-SORT",
                name="T3 Sortation Area",
                terminal_id="T3",
                zone_type="sortation",
                capacity_bags_per_hour=12000,
                length_meters=500,
                num_devices=60,
                has_rfid=True,
                features={
                    "sorter_type": "Cross-belt",
                    "num_destinations": 60,
                    "recirculation_capacity": 500
                }
            ),
            BHSZone(
                zone_id="T3-MAKEUP-INT",
                name="T3 International Make-up Area",
                terminal_id="T3",
                zone_type="makeup",
                capacity_bags_per_hour=6000,
                length_meters=300,
                num_devices=30,
                has_rfid=True,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 12,
                    "uld_handling": True
                }
            ),
            BHSZone(
                zone_id="T3-MAKEUP-DOM",
                name="T3 Domestic Make-up Area",
                terminal_id="T3",
                zone_type="makeup",
                capacity_bags_per_hour=5000,
                length_meters=250,
                num_devices=24,
                has_rfid=True,
                features={
                    "carousel_type": "Race-track",
                    "lateral_devices": 10,
                    "uld_handling": True
                }
            ),
            BHSZone(
                zone_id="T3-CLAIM-INT",
                name="T3 International Claim Area",
                terminal_id="T3",
                zone_type="claim",
                capacity_bags_per_hour=6000,
                length_meters=250,
                num_devices=8,
                has_rfid=True,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 16,
                    "customs_adjacent": True
                }
            ),
            BHSZone(
                zone_id="T3-CLAIM-DOM",
                name="T3 Domestic Claim Area",
                terminal_id="T3",
                zone_type="claim",
                capacity_bags_per_hour=5000,
                length_meters=200,
                num_devices=6,
                has_rfid=True,
                features={
                    "carousel_type": "Oval",
                    "display_boards": 12
                }
            ),
            BHSZone(
                zone_id="T3-TRANSFER",
                name="T3 Transfer Area",
                terminal_id="T3",
                zone_type="transfer",
                capacity_bags_per_hour=4000,
                length_meters=200,
                num_devices=20,
                has_rfid=True,
                features={
                    "sorter_type": "Cross-belt",
                    "customs_screening": True,
                    "security_screening": True
                }
            )
        ]
        
        # Define transfer routes
        transfer_routes = [
            TransferRoute(
                route_id="T1-T1",
                origin_terminal="T1",
                destination_terminal="T1",
                via_zones=["T1-SORT"],
                distance_meters=200,
                typical_transit_time_minutes=15,
                requires_security=False,
                features={
                    "bottlenecks": ["T1-SORT"],
                    "automation_level": "High"
                }
            ),
            TransferRoute(
                route_id="T1-T2",
                origin_terminal="T1",
                destination_terminal="T2",
                via_zones=["T1-SORT", "T2-SORT"],
                distance_meters=2500,
                typical_transit_time_minutes=45,
                requires_security=True,
                features={
                    "bottlenecks": ["Inter-terminal transport"],
                    "automation_level": "Low",
                    "transport_type": "Vehicle"
                }
            ),
            TransferRoute(
                route_id="T1-T3",
                origin_terminal="T1",
                destination_terminal="T3",
                via_zones=["T1-SORT", "T3-TRANSFER", "T3-SORT"],
                distance_meters=3000,
                typical_transit_time_minutes=50,
                requires_security=True,
                features={
                    "bottlenecks": ["Inter-terminal transport"],
                    "automation_level": "Medium",
                    "transport_type": "Vehicle"
                }
            ),
            TransferRoute(
                route_id="T2-T1",
                origin_terminal="T2",
                destination_terminal="T1",
                via_zones=["T2-SORT", "T1-SORT"],
                distance_meters=2500,
                typical_transit_time_minutes=45,
                requires_security=True,
                features={
                    "bottlenecks": ["Inter-terminal transport"],
                    "automation_level": "Low",
                    "transport_type": "Vehicle"
                }
            ),
            TransferRoute(
                route_id="T2-T2",
                origin_terminal="T2",
                destination_terminal="T2",
                via_zones=["T2-SORT"],
                distance_meters=150,
                typical_transit_time_minutes=12,
                requires_security=False,
                features={
                    "bottlenecks": ["T2-SORT"],
                    "automation_level": "High"
                }
            ),
            TransferRoute(
                route_id="T2-T3",
                origin_terminal="T2",
                destination_terminal="T3",
                via_zones=["T2-SORT", "T3-TRANSFER", "T3-SORT"],
                distance_meters=2800,
                typical_transit_time_minutes=48,
                requires_security=True,
                features={
                    "bottlenecks": ["Inter-terminal transport"],
                    "automation_level": "Medium",
                    "transport_type": "Vehicle"
                }
            ),
            TransferRoute(
                route_id="T3-T1",
                origin_terminal="T3",
                destination_terminal="T1",
                via_zones=["T3-TRANSFER", "T1-SORT"],
                distance_meters=3000,
                typical_transit_time_minutes=50,
                requires_security=True,
                features={
                    "bottlenecks": ["Inter-terminal transport"],
                    "automation_level": "Medium",
                    "transport_type": "Vehicle"
                }
            ),
            TransferRoute(
                route_id="T3-T2",
                origin_terminal="T3",
                destination_terminal="T2",
                via_zones=["T3-TRANSFER", "T2-SORT"],
                distance_meters=2800,
                typical_transit_time_minutes=48,
                requires_security=True,
                features={
                    "bottlenecks": ["Inter-terminal transport"],
                    "automation_level": "Medium",
                    "transport_type": "Vehicle"
                }
            ),
            TransferRoute(
                route_id="T3-T3-INT-DOM",
                origin_terminal="T3",
                destination_terminal="T3",
                via_zones=["T3-TRANSFER", "T3-SORT"],
                distance_meters=400,
                typical_transit_time_minutes=25,
                requires_customs=True,
                requires_security=True,
                features={
                    "bottlenecks": ["Customs screening"],
                    "automation_level": "High",
                    "transfer_type": "International to Domestic"
                }
            ),
            TransferRoute(
                route_id="T3-T3-DOM-INT",
                origin_terminal="T3",
                destination_terminal="T3",
                via_zones=["T3-TRANSFER", "T3-SORT"],
                distance_meters=350,
                typical_transit_time_minutes=20,
                requires_security=True,
                features={
                    "bottlenecks": ["Security screening"],
                    "automation_level": "High",
                    "transfer_type": "Domestic to International"
                }
            ),
            TransferRoute(
                route_id="T3-T3-INT-INT",
                origin_terminal="T3",
                destination_terminal="T3",
                via_zones=["T3-TRANSFER", "T3-SORT"],
                distance_meters=300,
                typical_transit_time_minutes=18,
                requires_security=False,
                features={
                    "bottlenecks": [],
                    "automation_level": "High",
                    "transfer_type": "International to International"
                }
            ),
            TransferRoute(
                route_id="T3-T3-DOM-DOM",
                origin_terminal="T3",
                destination_terminal="T3",
                via_zones=["T3-TRANSFER", "T3-SORT"],
                distance_meters=250,
                typical_transit_time_minutes=15,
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
            airport_code="DEL",
            name="Indira Gandhi International Airport",
            city="Delhi",
            country="India",
            terminals=terminals,
            bhs_zones=bhs_zones,
            transfer_routes=transfer_routes,
            annual_passenger_traffic=69900000,  # ~70 million passengers
            annual_baggage_volume=52000000,  # ~52 million bags
            peak_hour_flights=80,
            international_domestic_ratio=0.35,  # 35% international, 65% domestic
            transfer_percentage=15.0,  # 15% transfer passengers
            timezone="Asia/Kolkata",
            features={
                "airport_type": "Hub",
                "runways": 3,
                "operating_hours": "24/7",
                "peak_seasons": ["Summer", "Winter Holidays", "Diwali"],
                "special_considerations": [
                    "Fog delays in winter",
                    "Monsoon operational challenges",
                    "High VIP movement"
                ],
                "modernization_status": "Advanced",
                "bhs_technology_level": "High"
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
            if zone.capacity_bags_per_hour > 5000:  # High-capacity sorters have more merge points
                hotspots.append({
                    "zone_id": zone.zone_id,
                    "name": zone.name,
                    "risk_level": "High",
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
                "risk_level": "Medium",
                "reason": "Transfer area with multiple input/output lines",
                "recommended_sensors": ["Photo eye", "RFID reader", "Queue length"]
            })
                
        return hotspots
        
    def get_ai_implementation_plan(self) -> Dict[str, Any]:
        """Get an AI implementation plan specific to this airport."""
        return {
            "priority_use_cases": [
                {
                    "name": "Jam Prediction for T3 Sortation",
                    "description": "Implement jam prediction for the high-capacity cross-belt sorter in T3",
                    "target_zones": ["T3-SORT"],
                    "expected_benefit": "30% reduction in sorter downtime",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Motor current", "Vibration", "Photo eye", "Belt speed"]
                },
                {
                    "name": "Transfer Success Optimization",
                    "description": "Optimize international-domestic transfers in T3",
                    "target_zones": ["T3-TRANSFER", "T3-SORT"],
                    "expected_benefit": "25% improvement in tight connection success rate",
                    "implementation_complexity": "High",
                    "required_sensors": ["RFID", "Barcode readers", "Photo eye"]
                },
                {
                    "name": "EDS Throughput Optimization",
                    "description": "Optimize EDS screening to reduce security bottlenecks",
                    "target_zones": ["T3-SCREEN", "T1-SCREEN"],
                    "expected_benefit": "20% increase in screening throughput",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["Queue length", "Processing time", "Alarm rate"]
                },
                {
                    "name": "Early Bag Storage Optimization",
                    "description": "Optimize EBS retrieval sequencing for T3",
                    "target_zones": ["T3-EBS"],
                    "expected_benefit": "40% reduction in peak makeup congestion",
                    "implementation_complexity": "Medium",
                    "required_sensors": ["RFID", "Storage/retrieval timestamps"]
                },
                {
                    "name": "Inter-terminal Transfer Optimization",
                    "description": "Improve baggage handling for transfers between terminals",
                    "target_zones": ["T1-SORT", "T2-SORT", "T3-TRANSFER"],
                    "expected_benefit": "15% reduction in transfer times",
                    "implementation_complexity": "High",
                    "required_sensors": ["RFID", "GPS tracking", "Vehicle telemetry"]
                }
            ],
            "implementation_phases": [
                {
                    "phase": "1",
                    "duration_months": 3,
                    "focus": "Sensor deployment and data collection",
                    "deliverables": ["Sensor network", "Data pipeline", "Baseline KPIs"]
                },
                {
                    "phase": "2",
                    "duration_months": 4,
                    "focus": "Model development and testing",
                    "deliverables": ["Jam prediction model", "ETA prediction model", "Transfer optimization model"]
                },
                {
                    "phase": "3",
                    "duration_months": 2,
                    "focus": "Integration and deployment",
                    "deliverables": ["System integration", "Operator dashboards", "Passenger app integration"]
                },
                {
                    "phase": "4",
                    "duration_months": 3,
                    "focus": "Optimization and expansion",
                    "deliverables": ["Performance tuning", "Additional use cases", "ROI assessment"]
                }
            ],
            "key_stakeholders": [
                "Delhi International Airport Limited (DIAL)",
                "Air India (Hub Carrier)",
                "Bureau of Civil Aviation Security (BCAS)",
                "Customs and Immigration",
                "Ground Handling Agencies"
            ],
            "expected_outcomes": {
                "dwell_time_reduction": "25%",
                "jam_reduction": "40%",
                "transfer_success_improvement": "30%",
                "passenger_satisfaction_increase": "15%",
                "operational_cost_reduction": "12%"
            },
            "special_considerations": [
                "Integration with existing CUTE/CUSS systems",
                "Winter fog contingency planning",
                "High VIP movement protocols",
                "Phased implementation to minimize operational disruption"
            ]
        }
        
    def get_kpi_targets(self) -> Dict[str, Any]:
        """Get KPI targets specific to this airport."""
        return {
            "operational_kpis": {
                "average_dwell_time_minutes": {
                    "current": 45,
                    "target": 30,
                    "improvement": "33%"
                },
                "jam_incidents_per_day": {
                    "current": 8,
                    "target": 3,
                    "improvement": "63%"
                },
                "mean_time_to_repair_minutes": {
                    "current": 35,
                    "target": 20,
                    "improvement": "43%"
                },
                "tag_read_rate_percent": {
                    "current": 92,
                    "target": 99,
                    "improvement": "7%"
                },
                "transfer_success_rate_percent": {
                    "current": 85,
                    "target": 97,
                    "improvement": "14%"
                },
                "mishandled_bags_per_1000": {
                    "current": 6,
                    "target": 2,
                    "improvement": "67%"
                },
                "peak_hour_throughput_bags": {
                    "current": 8000,
                    "target": 12000,
                    "improvement": "50%"
                }
            },
            "passenger_experience_kpis": {
                "baggage_delivery_first_bag_minutes": {
                    "current": 18,
                    "target": 12,
                    "improvement": "33%"
                },
                "baggage_delivery_last_bag_minutes": {
                    "current": 35,
                    "target": 25,
                    "improvement": "29%"
                },
                "tracking_information_accuracy_percent": {
                    "current": 80,
                    "target": 98,
                    "improvement": "23%"
                },
                "passenger_satisfaction_score": {
                    "current": 3.6,
                    "target": 4.5,
                    "improvement": "25%"
                }
            },
            "financial_kpis": {
                "operational_cost_per_bag_inr": {
                    "current": 120,
                    "target": 95,
                    "improvement": "21%"
                },
                "energy_consumption_per_bag_kwh": {
                    "current": 0.8,
                    "target": 0.6,
                    "improvement": "25%"
                },
                "maintenance_cost_reduction_percent": {
                    "current": 0,
                    "target": 30,
                    "improvement": "30%"
                },
                "staff_productivity_bags_per_hour": {
                    "current": 40,
                    "target": 60,
                    "improvement": "50%"
                }
            }
        }