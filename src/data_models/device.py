from datetime import datetime
from typing import Dict, Optional, List
from dataclasses import dataclass, field
from enum import Enum


class DeviceType(Enum):
    """Enum representing the types of devices in the baggage handling system."""
    ATR = "ATR"  # Automatic Tag Reader
    EDS = "EDS"  # Explosive Detection System
    XRAY = "XRAY"  # X-Ray machine
    CONVEYOR = "CONVEYOR"  # Conveyor belt
    DIVERTER = "DIVERTER"  # Diverter mechanism
    MERGE = "MERGE"  # Merge point
    SORTER = "SORTER"  # Sorting mechanism
    RFID_READER = "RFID_READER"  # RFID reader
    PHOTO_EYE = "PHOTO_EYE"  # Photo eye sensor
    SCALE = "SCALE"  # Weighing scale
    MOTOR = "MOTOR"  # Motor
    ENCODER = "ENCODER"  # Encoder
    PLC = "PLC"  # Programmable Logic Controller
    CAMERA = "CAMERA"  # Camera
    BARCODE_SCANNER = "BARCODE_SCANNER"  # Barcode scanner
    MANUAL_ENCODE = "MANUAL_ENCODE"  # Manual encoding station
    MAKE_UP_CAROUSEL = "MAKE_UP_CAROUSEL"  # Make-up carousel
    CLAIM_CAROUSEL = "CLAIM_CAROUSEL"  # Claim carousel


class DeviceStatus(Enum):
    """Enum representing the possible statuses of a device."""
    ONLINE = "ONLINE"  # Device is online and operational
    OFFLINE = "OFFLINE"  # Device is offline
    MAINTENANCE = "MAINTENANCE"  # Device is under maintenance
    ERROR = "ERROR"  # Device has an error
    DEGRADED = "DEGRADED"  # Device is operating in degraded mode
    STANDBY = "STANDBY"  # Device is on standby


@dataclass
class DeviceMetrics:
    """Metrics collected from a device."""
    throughput: int = 0  # Number of bags processed
    error_count: int = 0  # Number of errors
    jam_count: int = 0  # Number of jams
    uptime_seconds: int = 0  # Uptime in seconds
    downtime_seconds: int = 0  # Downtime in seconds
    read_rate: float = 0.0  # Read rate (for readers)
    motor_current: Optional[float] = None  # Motor current draw
    temperature: Optional[float] = None  # Temperature
    vibration: Optional[float] = None  # Vibration level
    last_maintenance: Optional[datetime] = None  # Last maintenance time


@dataclass
class Device:
    """Represents a device in the baggage handling system."""
    device_id: str  # Unique identifier for the device
    name: str  # Human-readable name
    type: DeviceType  # Type of device
    location: str  # Physical location in the airport
    status: DeviceStatus  # Current status
    ip_address: Optional[str] = None  # IP address if networked
    manufacturer: Optional[str] = None  # Manufacturer
    model: Optional[str] = None  # Model number
    serial_number: Optional[str] = None  # Serial number
    firmware_version: Optional[str] = None  # Firmware version
    installation_date: Optional[datetime] = None  # Installation date
    last_maintenance_date: Optional[datetime] = None  # Last maintenance date
    next_maintenance_date: Optional[datetime] = None  # Next scheduled maintenance
    metrics: DeviceMetrics = field(default_factory=DeviceMetrics)  # Device metrics
    connected_devices: List[str] = field(default_factory=list)  # Connected device IDs
    config: Dict = field(default_factory=dict)  # Device configuration
    
    def update_status(self, new_status: DeviceStatus) -> None:
        """Update the device status."""
        self.status = new_status
        
    def is_operational(self) -> bool:
        """Check if the device is operational."""
        return self.status == DeviceStatus.ONLINE
        
    def increment_throughput(self) -> None:
        """Increment the throughput count."""
        self.metrics.throughput += 1
        
    def increment_error_count(self) -> None:
        """Increment the error count."""
        self.metrics.error_count += 1
        
    def increment_jam_count(self) -> None:
        """Increment the jam count."""
        self.metrics.jam_count += 1
        
    def update_metrics(self, metrics: Dict) -> None:
        """Update device metrics."""
        if "throughput" in metrics:
            self.metrics.throughput = metrics["throughput"]
        if "error_count" in metrics:
            self.metrics.error_count = metrics["error_count"]
        if "jam_count" in metrics:
            self.metrics.jam_count = metrics["jam_count"]
        if "uptime_seconds" in metrics:
            self.metrics.uptime_seconds = metrics["uptime_seconds"]
        if "downtime_seconds" in metrics:
            self.metrics.downtime_seconds = metrics["downtime_seconds"]
        if "read_rate" in metrics:
            self.metrics.read_rate = metrics["read_rate"]
        if "motor_current" in metrics:
            self.metrics.motor_current = metrics["motor_current"]
        if "temperature" in metrics:
            self.metrics.temperature = metrics["temperature"]
        if "vibration" in metrics:
            self.metrics.vibration = metrics["vibration"]
        if "last_maintenance" in metrics:
            self.metrics.last_maintenance = metrics["last_maintenance"]
        
    def to_dict(self) -> Dict:
        """Convert the device object to a dictionary for serialization."""
        return {
            "device_id": self.device_id,
            "name": self.name,
            "type": self.type.value,
            "location": self.location,
            "status": self.status.value,
            "ip_address": self.ip_address,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "serial_number": self.serial_number,
            "firmware_version": self.firmware_version,
            "installation_date": self.installation_date.isoformat() if self.installation_date else None,
            "last_maintenance_date": self.last_maintenance_date.isoformat() if self.last_maintenance_date else None,
            "next_maintenance_date": self.next_maintenance_date.isoformat() if self.next_maintenance_date else None,
            "metrics": {
                "throughput": self.metrics.throughput,
                "error_count": self.metrics.error_count,
                "jam_count": self.metrics.jam_count,
                "uptime_seconds": self.metrics.uptime_seconds,
                "downtime_seconds": self.metrics.downtime_seconds,
                "read_rate": self.metrics.read_rate,
                "motor_current": self.metrics.motor_current,
                "temperature": self.metrics.temperature,
                "vibration": self.metrics.vibration,
                "last_maintenance": self.metrics.last_maintenance.isoformat() if self.metrics.last_maintenance else None
            },
            "connected_devices": self.connected_devices,
            "config": self.config
        }