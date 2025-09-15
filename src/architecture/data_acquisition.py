from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
import threading
import time
import logging
import json
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class SensorConfig:
    """Configuration for a sensor."""
    sensor_id: str
    sensor_type: str  # e.g., 'photo_eye', 'rfid_reader', 'barcode_scanner'
    location: str
    ip_address: Optional[str] = None
    port: Optional[int] = None
    protocol: str = "http"  # e.g., 'http', 'mqtt', 'modbus'
    scan_rate_ms: int = 100
    timeout_ms: int = 1000
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GatewayConfig:
    """Configuration for a field gateway."""
    gateway_id: str
    ip_address: str
    port: int
    protocol: str  # e.g., 'opc_ua', 'mqtt', 'http'
    username: Optional[str] = None
    password: Optional[str] = None
    scan_rate_ms: int = 500
    timeout_ms: int = 2000
    sensors: List[str] = field(default_factory=list)  # List of sensor IDs connected to this gateway


class SensorInterface:
    """Interface for communicating with sensors."""
    
    def __init__(self, config: SensorConfig):
        self.config = config
        self.connected = False
        self.last_reading = None
        self.last_reading_time = None
        self.logger = logging.getLogger(f"{__name__}.SensorInterface.{config.sensor_id}")
        
    def connect(self) -> bool:
        """Connect to the sensor."""
        self.logger.info(f"Connecting to sensor {self.config.sensor_id} at {self.config.location}")
        # In a real implementation, this would establish the actual connection
        self.connected = True
        return self.connected
        
    def disconnect(self) -> None:
        """Disconnect from the sensor."""
        if self.connected:
            self.logger.info(f"Disconnecting from sensor {self.config.sensor_id}")
            # In a real implementation, this would close the actual connection
            self.connected = False
        
    def read(self) -> Dict[str, Any]:
        """Read data from the sensor."""
        if not self.connected:
            self.logger.error(f"Cannot read from sensor {self.config.sensor_id}: Not connected")
            return {}
            
        # In a real implementation, this would read the actual sensor data
        # For simulation, we'll return dummy values based on sensor type
        reading = {}
        now = datetime.now()
        
        if self.config.sensor_type == "photo_eye":
            reading = {
                "blocked": True,  # Simulated value
                "duration_ms": 150,  # Simulated value
                "signal_strength": 0.85  # Simulated value
            }
        elif self.config.sensor_type == "rfid_reader":
            reading = {
                "tag_id": "E200341201",  # Simulated value
                "read_time_ms": 20,  # Simulated value
                "signal_strength": 0.92  # Simulated value
            }
        elif self.config.sensor_type == "barcode_scanner":
            reading = {
                "barcode": "123-456789",  # Simulated value
                "symbology": "IATA_2D",  # Simulated value
                "confidence": 0.98  # Simulated value
            }
        elif self.config.sensor_type == "scale":
            reading = {
                "weight_kg": 23.5,  # Simulated value
                "stable": True  # Simulated value
            }
        elif self.config.sensor_type == "motor_sensor":
            reading = {
                "current_draw": 2.7,  # Simulated value
                "rpm": 1750,  # Simulated value
                "temperature": 45.2  # Simulated value
            }
        elif self.config.sensor_type == "vibration_sensor":
            reading = {
                "amplitude": 0.05,  # Simulated value
                "frequency": 60.0,  # Simulated value
                "axis": {"x": 0.03, "y": 0.04, "z": 0.02}  # Simulated values
            }
        else:
            reading = {"value": 42}  # Generic simulated value
            
        # Add metadata
        reading["sensor_id"] = self.config.sensor_id
        reading["sensor_type"] = self.config.sensor_type
        reading["location"] = self.config.location
        reading["timestamp"] = now.isoformat()
        
        self.last_reading = reading
        self.last_reading_time = now
        
        return reading


class GatewayInterface:
    """Interface for communicating with field gateways."""
    
    def __init__(self, config: GatewayConfig, sensors: Dict[str, SensorInterface]):
        self.config = config
        self.sensors = {sensor_id: sensors[sensor_id] for sensor_id in config.sensors if sensor_id in sensors}
        self.connected = False
        self.logger = logging.getLogger(f"{__name__}.GatewayInterface.{config.gateway_id}")
        
    def connect(self) -> bool:
        """Connect to the gateway."""
        self.logger.info(f"Connecting to gateway {self.config.gateway_id} at {self.config.ip_address}:{self.config.port}")
        # In a real implementation, this would establish the actual connection
        self.connected = True
        return self.connected
        
    def disconnect(self) -> None:
        """Disconnect from the gateway."""
        if self.connected:
            self.logger.info(f"Disconnecting from gateway {self.config.gateway_id}")
            # In a real implementation, this would close the actual connection
            self.connected = False
            
    def read_all_sensors(self) -> Dict[str, Dict[str, Any]]:
        """Read data from all sensors connected to this gateway."""
        if not self.connected:
            self.logger.error(f"Cannot read sensors: Not connected to gateway {self.config.gateway_id}")
            return {}
            
        results = {}
        for sensor_id, sensor in self.sensors.items():
            try:
                results[sensor_id] = sensor.read()
            except Exception as e:
                self.logger.error(f"Error reading sensor {sensor_id}: {e}")
                results[sensor_id] = {"error": str(e)}
                
        return results
        
    def read_sensor(self, sensor_id: str) -> Dict[str, Any]:
        """Read data from a specific sensor."""
        if not self.connected:
            self.logger.error(f"Cannot read sensor: Not connected to gateway {self.config.gateway_id}")
            return {}
            
        if sensor_id not in self.sensors:
            self.logger.error(f"Sensor {sensor_id} not connected to gateway {self.config.gateway_id}")
            return {}
            
        try:
            return self.sensors[sensor_id].read()
        except Exception as e:
            self.logger.error(f"Error reading sensor {sensor_id}: {e}")
            return {"error": str(e)}


class DataAcquisitionLayer:
    """Data acquisition layer for collecting data from sensors and gateways."""
    
    def __init__(self):
        self.sensors: Dict[str, SensorInterface] = {}
        self.gateways: Dict[str, GatewayInterface] = {}
        self.polling_threads: Dict[str, threading.Thread] = {}
        self.stop_polling = threading.Event()
        self.data_callbacks: List[Callable[[Dict[str, Any]], None]] = []
        self.logger = logging.getLogger(f"{__name__}.DataAcquisitionLayer")
        
    def add_sensor(self, config: SensorConfig) -> None:
        """Add a sensor to the data acquisition layer."""
        if config.sensor_id in self.sensors:
            self.logger.warning(f"Sensor {config.sensor_id} already exists, replacing")
            
        self.sensors[config.sensor_id] = SensorInterface(config)
        self.logger.info(f"Added sensor {config.sensor_id}")
        
    def add_gateway(self, config: GatewayConfig) -> None:
        """Add a gateway to the data acquisition layer."""
        if config.gateway_id in self.gateways:
            self.logger.warning(f"Gateway {config.gateway_id} already exists, replacing")
            
        self.gateways[config.gateway_id] = GatewayInterface(config, self.sensors)
        self.logger.info(f"Added gateway {config.gateway_id}")
        
    def connect_all(self) -> None:
        """Connect to all sensors and gateways."""
        for sensor_id, sensor in self.sensors.items():
            try:
                sensor.connect()
            except Exception as e:
                self.logger.error(f"Failed to connect to sensor {sensor_id}: {e}")
                
        for gateway_id, gateway in self.gateways.items():
            try:
                gateway.connect()
            except Exception as e:
                self.logger.error(f"Failed to connect to gateway {gateway_id}: {e}")
                
    def disconnect_all(self) -> None:
        """Disconnect from all sensors and gateways."""
        self.stop_polling.set()
        
        for thread in self.polling_threads.values():
            thread.join(timeout=5.0)
            
        for sensor_id, sensor in self.sensors.items():
            try:
                sensor.disconnect()
            except Exception as e:
                self.logger.error(f"Error disconnecting from sensor {sensor_id}: {e}")
                
        for gateway_id, gateway in self.gateways.items():
            try:
                gateway.disconnect()
            except Exception as e:
                self.logger.error(f"Error disconnecting from gateway {gateway_id}: {e}")
                
    def register_data_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Register a callback to receive sensor data."""
        self.data_callbacks.append(callback)
        
    def start_polling(self) -> None:
        """Start polling sensors and gateways for data."""
        self.stop_polling.clear()
        
        # Start polling direct sensors
        for sensor_id, sensor in self.sensors.items():
            # Only poll sensors that aren't connected to a gateway
            if not any(sensor_id in gateway.sensors for gateway in self.gateways.values()):
                thread = threading.Thread(
                    target=self._poll_sensor,
                    args=(sensor_id, sensor),
                    daemon=True
                )
                self.polling_threads[f"sensor_{sensor_id}"] = thread
                thread.start()
                
        # Start polling gateways
        for gateway_id, gateway in self.gateways.items():
            thread = threading.Thread(
                target=self._poll_gateway,
                args=(gateway_id, gateway),
                daemon=True
            )
            self.polling_threads[f"gateway_{gateway_id}"] = thread
            thread.start()
            
    def _poll_sensor(self, sensor_id: str, sensor: SensorInterface) -> None:
        """Poll a sensor for data at the configured scan rate."""
        while not self.stop_polling.is_set():
            try:
                if sensor.connected:
                    data = sensor.read()
                    self._notify_callbacks(data)
            except Exception as e:
                self.logger.error(f"Error polling sensor {sensor_id}: {e}")
                
            # Sleep for the configured scan rate
            time.sleep(sensor.config.scan_rate_ms / 1000.0)
            
    def _poll_gateway(self, gateway_id: str, gateway: GatewayInterface) -> None:
        """Poll a gateway for data at the configured scan rate."""
        while not self.stop_polling.is_set():
            try:
                if gateway.connected:
                    data_dict = gateway.read_all_sensors()
                    for sensor_data in data_dict.values():
                        self._notify_callbacks(sensor_data)
            except Exception as e:
                self.logger.error(f"Error polling gateway {gateway_id}: {e}")
                
            # Sleep for the configured scan rate
            time.sleep(gateway.config.scan_rate_ms / 1000.0)
            
    def _notify_callbacks(self, data: Dict[str, Any]) -> None:
        """Notify all registered callbacks with the sensor data."""
        for callback in self.data_callbacks:
            try:
                callback(data)
            except Exception as e:
                self.logger.error(f"Error in data callback: {e}")
                
    def get_sensor(self, sensor_id: str) -> Optional[SensorInterface]:
        """Get a sensor interface by ID."""
        return self.sensors.get(sensor_id)
        
    def get_gateway(self, gateway_id: str) -> Optional[GatewayInterface]:
        """Get a gateway interface by ID."""
        return self.gateways.get(gateway_id)
        
    def read_sensor(self, sensor_id: str) -> Dict[str, Any]:
        """Read data from a specific sensor."""
        sensor = self.get_sensor(sensor_id)
        if not sensor:
            self.logger.error(f"Sensor {sensor_id} not found")
            return {}
            
        return sensor.read()