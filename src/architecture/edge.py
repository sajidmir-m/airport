from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, field
import threading
import time
import logging
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class PLCConfig:
    """Configuration for a PLC connection."""
    plc_id: str
    ip_address: str
    port: int
    protocol: str  # e.g., 'modbus', 'profinet', 'ethernet_ip'
    scan_rate_ms: int = 100
    timeout_ms: int = 1000
    retry_count: int = 3
    tags: Dict[str, Dict] = field(default_factory=dict)  # Tag configurations


@dataclass
class SCADAConfig:
    """Configuration for a SCADA connection."""
    scada_id: str
    ip_address: str
    port: int
    protocol: str  # e.g., 'opc_ua', 'opc_da', 'modbus'
    username: Optional[str] = None
    password: Optional[str] = None
    scan_rate_ms: int = 500
    timeout_ms: int = 2000
    retry_count: int = 3
    tags: Dict[str, Dict] = field(default_factory=dict)  # Tag configurations


class PLCInterface:
    """Interface for communicating with PLCs."""
    
    def __init__(self, config: PLCConfig):
        self.config = config
        self.connected = False
        self.last_values = {}
        self.logger = logging.getLogger(f"{__name__}.PLCInterface.{config.plc_id}")
        
    def connect(self) -> bool:
        """Connect to the PLC."""
        self.logger.info(f"Connecting to PLC {self.config.plc_id} at {self.config.ip_address}:{self.config.port}")
        # In a real implementation, this would establish the actual connection
        # based on the protocol (Modbus, Profinet, EtherNet/IP, etc.)
        self.connected = True
        return self.connected
        
    def disconnect(self) -> None:
        """Disconnect from the PLC."""
        if self.connected:
            self.logger.info(f"Disconnecting from PLC {self.config.plc_id}")
            # In a real implementation, this would close the actual connection
            self.connected = False
        
    def read_tag(self, tag_name: str) -> Any:
        """Read a tag value from the PLC."""
        if not self.connected:
            self.logger.error(f"Cannot read tag {tag_name}: Not connected to PLC {self.config.plc_id}")
            return None
            
        if tag_name not in self.config.tags:
            self.logger.error(f"Tag {tag_name} not configured for PLC {self.config.plc_id}")
            return None
            
        # In a real implementation, this would read the actual tag value
        # For simulation, we'll return a dummy value
        tag_config = self.config.tags[tag_name]
        tag_type = tag_config.get('type', 'int')
        
        # Simulate reading a value based on tag type
        if tag_type == 'bool':
            value = True  # Simulated value
        elif tag_type == 'int':
            value = 42  # Simulated value
        elif tag_type == 'float':
            value = 3.14  # Simulated value
        elif tag_type == 'string':
            value = "PLC_DATA"  # Simulated value
        else:
            value = None
            
        self.last_values[tag_name] = value
        return value
        
    def write_tag(self, tag_name: str, value: Any) -> bool:
        """Write a value to a PLC tag."""
        if not self.connected:
            self.logger.error(f"Cannot write tag {tag_name}: Not connected to PLC {self.config.plc_id}")
            return False
            
        if tag_name not in self.config.tags:
            self.logger.error(f"Tag {tag_name} not configured for PLC {self.config.plc_id}")
            return False
            
        # In a real implementation, this would write the actual value to the tag
        self.logger.info(f"Writing value {value} to tag {tag_name} on PLC {self.config.plc_id}")
        self.last_values[tag_name] = value
        return True
        
    def read_all_tags(self) -> Dict[str, Any]:
        """Read all configured tags from the PLC."""
        if not self.connected:
            self.logger.error(f"Cannot read tags: Not connected to PLC {self.config.plc_id}")
            return {}
            
        result = {}
        for tag_name in self.config.tags:
            result[tag_name] = self.read_tag(tag_name)
            
        return result


class SCADAInterface:
    """Interface for communicating with SCADA systems."""
    
    def __init__(self, config: SCADAConfig):
        self.config = config
        self.connected = False
        self.subscription_callbacks = {}
        self.logger = logging.getLogger(f"{__name__}.SCADAInterface.{config.scada_id}")
        
    def connect(self) -> bool:
        """Connect to the SCADA system."""
        self.logger.info(f"Connecting to SCADA {self.config.scada_id} at {self.config.ip_address}:{self.config.port}")
        # In a real implementation, this would establish the actual connection
        # based on the protocol (OPC UA, OPC DA, etc.)
        self.connected = True
        return self.connected
        
    def disconnect(self) -> None:
        """Disconnect from the SCADA system."""
        if self.connected:
            self.logger.info(f"Disconnecting from SCADA {self.config.scada_id}")
            # In a real implementation, this would close the actual connection
            self.connected = False
            
    def read_tag(self, tag_name: str) -> Any:
        """Read a tag value from the SCADA system."""
        if not self.connected:
            self.logger.error(f"Cannot read tag {tag_name}: Not connected to SCADA {self.config.scada_id}")
            return None
            
        if tag_name not in self.config.tags:
            self.logger.error(f"Tag {tag_name} not configured for SCADA {self.config.scada_id}")
            return None
            
        # In a real implementation, this would read the actual tag value
        # For simulation, we'll return a dummy value
        tag_config = self.config.tags[tag_name]
        tag_type = tag_config.get('type', 'int')
        
        # Simulate reading a value based on tag type
        if tag_type == 'bool':
            value = False  # Simulated value
        elif tag_type == 'int':
            value = 100  # Simulated value
        elif tag_type == 'float':
            value = 2.718  # Simulated value
        elif tag_type == 'string':
            value = "SCADA_DATA"  # Simulated value
        else:
            value = None
            
        return value
        
    def subscribe_to_tag(self, tag_name: str, callback: Callable[[str, Any], None]) -> bool:
        """Subscribe to changes in a tag value."""
        if not self.connected:
            self.logger.error(f"Cannot subscribe to tag {tag_name}: Not connected to SCADA {self.config.scada_id}")
            return False
            
        if tag_name not in self.config.tags:
            self.logger.error(f"Tag {tag_name} not configured for SCADA {self.config.scada_id}")
            return False
            
        # Store the callback
        if tag_name not in self.subscription_callbacks:
            self.subscription_callbacks[tag_name] = []
        self.subscription_callbacks[tag_name].append(callback)
        
        self.logger.info(f"Subscribed to tag {tag_name} on SCADA {self.config.scada_id}")
        return True
        
    def unsubscribe_from_tag(self, tag_name: str, callback: Callable[[str, Any], None]) -> bool:
        """Unsubscribe from changes in a tag value."""
        if tag_name not in self.subscription_callbacks:
            return False
            
        if callback in self.subscription_callbacks[tag_name]:
            self.subscription_callbacks[tag_name].remove(callback)
            self.logger.info(f"Unsubscribed from tag {tag_name} on SCADA {self.config.scada_id}")
            return True
            
        return False
        
    def _notify_subscribers(self, tag_name: str, value: Any) -> None:
        """Notify subscribers of a tag value change."""
        if tag_name in self.subscription_callbacks:
            for callback in self.subscription_callbacks[tag_name]:
                try:
                    callback(tag_name, value)
                except Exception as e:
                    self.logger.error(f"Error in subscriber callback for tag {tag_name}: {e}")


class EdgeLayer:
    """Edge layer for interfacing with PLCs and SCADA systems."""
    
    def __init__(self):
        self.plcs: Dict[str, PLCInterface] = {}
        self.scada_systems: Dict[str, SCADAInterface] = {}
        self.polling_threads: Dict[str, threading.Thread] = {}
        self.stop_polling = threading.Event()
        self.logger = logging.getLogger(f"{__name__}.EdgeLayer")
        
    def add_plc(self, config: PLCConfig) -> None:
        """Add a PLC to the edge layer."""
        if config.plc_id in self.plcs:
            self.logger.warning(f"PLC {config.plc_id} already exists, replacing")
            
        self.plcs[config.plc_id] = PLCInterface(config)
        self.logger.info(f"Added PLC {config.plc_id}")
        
    def add_scada(self, config: SCADAConfig) -> None:
        """Add a SCADA system to the edge layer."""
        if config.scada_id in self.scada_systems:
            self.logger.warning(f"SCADA {config.scada_id} already exists, replacing")
            
        self.scada_systems[config.scada_id] = SCADAInterface(config)
        self.logger.info(f"Added SCADA {config.scada_id}")
        
    def connect_all(self) -> None:
        """Connect to all PLCs and SCADA systems."""
        for plc_id, plc in self.plcs.items():
            try:
                plc.connect()
            except Exception as e:
                self.logger.error(f"Failed to connect to PLC {plc_id}: {e}")
                
        for scada_id, scada in self.scada_systems.items():
            try:
                scada.connect()
            except Exception as e:
                self.logger.error(f"Failed to connect to SCADA {scada_id}: {e}")
                
    def disconnect_all(self) -> None:
        """Disconnect from all PLCs and SCADA systems."""
        self.stop_polling.set()
        
        for thread in self.polling_threads.values():
            thread.join(timeout=5.0)
            
        for plc_id, plc in self.plcs.items():
            try:
                plc.disconnect()
            except Exception as e:
                self.logger.error(f"Error disconnecting from PLC {plc_id}: {e}")
                
        for scada_id, scada in self.scada_systems.items():
            try:
                scada.disconnect()
            except Exception as e:
                self.logger.error(f"Error disconnecting from SCADA {scada_id}: {e}")
                
    def start_polling(self, callback: Callable[[str, Dict[str, Any]], None]) -> None:
        """Start polling PLCs for data."""
        self.stop_polling.clear()
        
        for plc_id, plc in self.plcs.items():
            thread = threading.Thread(
                target=self._poll_plc,
                args=(plc_id, plc, callback),
                daemon=True
            )
            self.polling_threads[plc_id] = thread
            thread.start()
            
    def _poll_plc(self, plc_id: str, plc: PLCInterface, callback: Callable[[str, Dict[str, Any]], None]) -> None:
        """Poll a PLC for data at the configured scan rate."""
        while not self.stop_polling.is_set():
            try:
                if plc.connected:
                    data = plc.read_all_tags()
                    callback(plc_id, data)
            except Exception as e:
                self.logger.error(f"Error polling PLC {plc_id}: {e}")
                
            # Sleep for the configured scan rate
            time.sleep(plc.config.scan_rate_ms / 1000.0)
            
    def get_plc(self, plc_id: str) -> Optional[PLCInterface]:
        """Get a PLC interface by ID."""
        return self.plcs.get(plc_id)
        
    def get_scada(self, scada_id: str) -> Optional[SCADAInterface]:
        """Get a SCADA interface by ID."""
        return self.scada_systems.get(scada_id)
        
    def read_plc_tag(self, plc_id: str, tag_name: str) -> Any:
        """Read a tag from a specific PLC."""
        plc = self.get_plc(plc_id)
        if not plc:
            self.logger.error(f"PLC {plc_id} not found")
            return None
            
        return plc.read_tag(tag_name)
        
    def write_plc_tag(self, plc_id: str, tag_name: str, value: Any) -> bool:
        """Write a tag to a specific PLC."""
        plc = self.get_plc(plc_id)
        if not plc:
            self.logger.error(f"PLC {plc_id} not found")
            return False
            
        return plc.write_tag(tag_name, value)
        
    def read_scada_tag(self, scada_id: str, tag_name: str) -> Any:
        """Read a tag from a specific SCADA system."""
        scada = self.get_scada(scada_id)
        if not scada:
            self.logger.error(f"SCADA {scada_id} not found")
            return None
            
        return scada.read_tag(tag_name)
        
    def subscribe_to_scada_tag(self, scada_id: str, tag_name: str, callback: Callable[[str, Any], None]) -> bool:
        """Subscribe to changes in a SCADA tag."""
        scada = self.get_scada(scada_id)
        if not scada:
            self.logger.error(f"SCADA {scada_id} not found")
            return False
            
        return scada.subscribe_to_tag(tag_name, callback)