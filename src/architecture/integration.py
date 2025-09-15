from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, field
import logging
import json
from datetime import datetime, timedelta
import uuid
import threading
import time
import requests
from enum import Enum, auto

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class IntegrationType(Enum):
    """Types of external system integrations."""
    DCS = auto()  # Departure Control System
    AODB = auto()  # Airport Operational Database
    FIDS = auto()  # Flight Information Display System
    SITA_BMS = auto()  # SITA Baggage Management System
    CUSTOMS = auto()  # Customs and Border Protection
    AIRLINE_API = auto()  # Airline API
    IATA_BSM = auto()  # IATA Baggage Source Message


class IntegrationStatus(Enum):
    """Status of an integration connection."""
    CONNECTED = auto()
    DISCONNECTED = auto()
    ERROR = auto()
    RECONNECTING = auto()


@dataclass
class IntegrationConfig:
    """Configuration for an external system integration."""
    integration_type: IntegrationType
    name: str
    endpoint_url: str
    auth_type: str = "none"  # none, basic, oauth, api_key
    username: Optional[str] = None
    password: Optional[str] = None
    api_key: Optional[str] = None
    oauth_token_url: Optional[str] = None
    client_id: Optional[str] = None
    client_secret: Optional[str] = None
    timeout_seconds: int = 30
    retry_attempts: int = 3
    retry_delay_seconds: int = 5
    heartbeat_interval_seconds: int = 60
    message_format: str = "json"  # json, xml, edifact


@dataclass
class MessageTemplate:
    """Template for messages sent to external systems."""
    template_id: str
    template_type: str
    content: str
    variables: List[str] = field(default_factory=list)
    description: str = ""


class IntegrationAdapter:
    """Base adapter for external system integration."""
    
    def __init__(self, config: IntegrationConfig):
        self.config = config
        self.status = IntegrationStatus.DISCONNECTED
        self.last_connected = None
        self.last_error = None
        self.message_templates: Dict[str, MessageTemplate] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._auth_token = None
        self._auth_expiry = None
        self._heartbeat_thread = None
        self._stop_heartbeat = threading.Event()
        
    def connect(self) -> bool:
        """Connect to the external system."""
        self.logger.info(f"Connecting to {self.config.name} ({self.config.integration_type.name})")
        
        try:
            # Authenticate if needed
            if self.config.auth_type != "none":
                self._authenticate()
                
            # Test connection
            self._test_connection()
            
            # Update status
            self.status = IntegrationStatus.CONNECTED
            self.last_connected = datetime.now()
            
            # Start heartbeat
            self._start_heartbeat()
            
            self.logger.info(f"Connected to {self.config.name}")
            return True
            
        except Exception as e:
            self.status = IntegrationStatus.ERROR
            self.last_error = str(e)
            self.logger.error(f"Failed to connect to {self.config.name}: {e}")
            return False
            
    def disconnect(self) -> None:
        """Disconnect from the external system."""
        self.logger.info(f"Disconnecting from {self.config.name}")
        
        # Stop heartbeat
        self._stop_heartbeat.set()
        if self._heartbeat_thread and self._heartbeat_thread.is_alive():
            self._heartbeat_thread.join(timeout=2.0)
            
        # Update status
        self.status = IntegrationStatus.DISCONNECTED
        self.logger.info(f"Disconnected from {self.config.name}")
        
    def send_message(self, message_type: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a message to the external system."""
        if self.status != IntegrationStatus.CONNECTED:
            self.logger.error(f"Cannot send message: Not connected to {self.config.name}")
            return {"success": False, "error": "Not connected"}
            
        try:
            # Format message
            message = self._format_message(message_type, data)
            
            # Send message
            response = self._send_request(message)
            
            # Parse response
            result = self._parse_response(response)
            
            self.logger.debug(f"Sent {message_type} message to {self.config.name}")
            return {"success": True, "result": result}
            
        except Exception as e:
            self.logger.error(f"Failed to send {message_type} message to {self.config.name}: {e}")
            return {"success": False, "error": str(e)}
            
    def receive_message(self, message_data: str) -> Dict[str, Any]:
        """Process a message received from the external system."""
        try:
            # Parse message
            message = self._parse_message(message_data)
            
            # Process message
            result = self._process_message(message)
            
            self.logger.debug(f"Received message from {self.config.name}")
            return {"success": True, "result": result}
            
        except Exception as e:
            self.logger.error(f"Failed to process message from {self.config.name}: {e}")
            return {"success": False, "error": str(e)}
            
    def add_message_template(self, template: MessageTemplate) -> None:
        """Add a message template."""
        self.message_templates[template.template_id] = template
        self.logger.debug(f"Added message template {template.template_id}")
        
    def _authenticate(self) -> None:
        """Authenticate with the external system."""
        if self.config.auth_type == "basic":
            # Basic authentication is handled in the request
            pass
        elif self.config.auth_type == "api_key":
            # API key authentication is handled in the request
            pass
        elif self.config.auth_type == "oauth":
            # OAuth authentication
            if not self.config.oauth_token_url or not self.config.client_id or not self.config.client_secret:
                raise ValueError("OAuth configuration is incomplete")
                
            # In a real implementation, this would get an OAuth token
            self._auth_token = f"dummy-oauth-token-{uuid.uuid4().hex}"
            self._auth_expiry = datetime.now() + timedelta(hours=1)
        else:
            raise ValueError(f"Unsupported authentication type: {self.config.auth_type}")
            
    def _test_connection(self) -> None:
        """Test the connection to the external system."""
        # In a real implementation, this would send a test request
        # For simulation, we'll just check if the endpoint URL is valid
        if not self.config.endpoint_url.startswith("http"):
            raise ValueError(f"Invalid endpoint URL: {self.config.endpoint_url}")
            
    def _format_message(self, message_type: str, data: Dict[str, Any]) -> str:
        """Format a message for the external system."""
        if message_type in self.message_templates:
            template = self.message_templates[message_type]
            # In a real implementation, this would use the template to format the message
            # For simulation, we'll just convert the data to the appropriate format
            if self.config.message_format == "json":
                return json.dumps(data)
            elif self.config.message_format == "xml":
                # Simple XML conversion for simulation
                xml = ["<message>"]
                for key, value in data.items():
                    xml.append(f"<{key}>{value}</{key}>")
                xml.append("</message>")
                return "\n".join(xml)
            elif self.config.message_format == "edifact":
                # Simple EDIFACT conversion for simulation
                return f"UNH+{uuid.uuid4().hex}+IFTMIN:D:01B:UN:EAN008'"
            else:
                return str(data)
        else:
            # No template, use default format
            if self.config.message_format == "json":
                return json.dumps(data)
            else:
                return str(data)
                
    def _send_request(self, message: str) -> str:
        """Send a request to the external system."""
        # In a real implementation, this would send an HTTP request
        # For simulation, we'll just return a dummy response
        return f"{{\"status\": \"ok\", \"message_id\": \"{uuid.uuid4().hex}\"}}"
        
    def _parse_response(self, response: str) -> Dict[str, Any]:
        """Parse a response from the external system."""
        # In a real implementation, this would parse the response
        # For simulation, we'll just convert it to a dictionary
        try:
            return json.loads(response)
        except:
            return {"raw_response": response}
            
    def _parse_message(self, message_data: str) -> Dict[str, Any]:
        """Parse a message received from the external system."""
        # In a real implementation, this would parse the message
        # For simulation, we'll just convert it to a dictionary
        try:
            return json.loads(message_data)
        except:
            return {"raw_message": message_data}
            
    def _process_message(self, message: Dict[str, Any]) -> Dict[str, Any]:
        """Process a message received from the external system."""
        # In a real implementation, this would process the message
        # For simulation, we'll just return the message
        return message
        
    def _start_heartbeat(self) -> None:
        """Start the heartbeat thread."""
        if self.config.heartbeat_interval_seconds <= 0:
            return
            
        self._stop_heartbeat.clear()
        self._heartbeat_thread = threading.Thread(
            target=self._heartbeat_loop,
            daemon=True
        )
        self._heartbeat_thread.start()
        
    def _heartbeat_loop(self) -> None:
        """Heartbeat loop to keep the connection alive."""
        while not self._stop_heartbeat.is_set():
            try:
                # Send heartbeat
                self._send_heartbeat()
                
                # Check if token needs to be refreshed
                if self.config.auth_type == "oauth" and self._auth_expiry and datetime.now() > self._auth_expiry:
                    self._authenticate()
                    
            except Exception as e:
                self.logger.error(f"Heartbeat error for {self.config.name}: {e}")
                self.status = IntegrationStatus.ERROR
                self.last_error = str(e)
                
                # Try to reconnect
                self.status = IntegrationStatus.RECONNECTING
                try:
                    self._authenticate()
                    self._test_connection()
                    self.status = IntegrationStatus.CONNECTED
                    self.last_connected = datetime.now()
                except Exception as reconnect_error:
                    self.logger.error(f"Failed to reconnect to {self.config.name}: {reconnect_error}")
                    self.status = IntegrationStatus.ERROR
                    self.last_error = str(reconnect_error)
                    
            # Sleep until next heartbeat
            self._stop_heartbeat.wait(self.config.heartbeat_interval_seconds)
            
    def _send_heartbeat(self) -> None:
        """Send a heartbeat to the external system."""
        # In a real implementation, this would send a heartbeat request
        # For simulation, we'll just log it
        self.logger.debug(f"Sent heartbeat to {self.config.name}")


class DCSAdapter(IntegrationAdapter):
    """Adapter for Departure Control System integration."""
    
    def __init__(self, config: IntegrationConfig):
        super().__init__(config)
        
    def get_flight_info(self, flight_number: str, departure_date: str) -> Dict[str, Any]:
        """Get flight information from the DCS."""
        data = {
            "flight_number": flight_number,
            "departure_date": departure_date
        }
        return self.send_message("get_flight_info", data)
        
    def update_bag_status(self, bag_tag: str, status: str, location: str) -> Dict[str, Any]:
        """Update bag status in the DCS."""
        data = {
            "bag_tag": bag_tag,
            "status": status,
            "location": location,
            "timestamp": datetime.now().isoformat()
        }
        return self.send_message("update_bag_status", data)
        
    def get_passenger_info(self, pnr: str) -> Dict[str, Any]:
        """Get passenger information from the DCS."""
        data = {
            "pnr": pnr
        }
        return self.send_message("get_passenger_info", data)


class AODBAdapter(IntegrationAdapter):
    """Adapter for Airport Operational Database integration."""
    
    def __init__(self, config: IntegrationConfig):
        super().__init__(config)
        
    def get_flight_schedule(self, date: str) -> Dict[str, Any]:
        """Get flight schedule from the AODB."""
        data = {
            "date": date
        }
        return self.send_message("get_flight_schedule", data)
        
    def get_gate_info(self, flight_number: str) -> Dict[str, Any]:
        """Get gate information from the AODB."""
        data = {
            "flight_number": flight_number
        }
        return self.send_message("get_gate_info", data)
        
    def update_flight_status(self, flight_number: str, status: str) -> Dict[str, Any]:
        """Update flight status in the AODB."""
        data = {
            "flight_number": flight_number,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        return self.send_message("update_flight_status", data)


class FIDSAdapter(IntegrationAdapter):
    """Adapter for Flight Information Display System integration."""
    
    def __init__(self, config: IntegrationConfig):
        super().__init__(config)
        
    def update_display(self, display_id: str, content: Dict[str, Any]) -> Dict[str, Any]:
        """Update a display in the FIDS."""
        data = {
            "display_id": display_id,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        return self.send_message("update_display", data)
        
    def get_display_status(self, display_id: str) -> Dict[str, Any]:
        """Get the status of a display in the FIDS."""
        data = {
            "display_id": display_id
        }
        return self.send_message("get_display_status", data)


class SITABMSAdapter(IntegrationAdapter):
    """Adapter for SITA Baggage Management System integration."""
    
    def __init__(self, config: IntegrationConfig):
        super().__init__(config)
        
    def send_bsm(self, bag_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a Baggage Source Message (BSM) to SITA BMS."""
        return self.send_message("bsm", bag_data)
        
    def send_bpm(self, bag_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a Baggage Process Message (BPM) to SITA BMS."""
        return self.send_message("bpm", bag_data)
        
    def query_bag(self, bag_tag: str) -> Dict[str, Any]:
        """Query bag information from SITA BMS."""
        data = {
            "bag_tag": bag_tag
        }
        return self.send_message("query_bag", data)


class CustomsAdapter(IntegrationAdapter):
    """Adapter for Customs and Border Protection integration."""
    
    def __init__(self, config: IntegrationConfig):
        super().__init__(config)
        
    def send_manifest(self, flight_number: str, manifest_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a manifest to Customs."""
        data = {
            "flight_number": flight_number,
            "manifest": manifest_data,
            "timestamp": datetime.now().isoformat()
        }
        return self.send_message("manifest", data)
        
    def get_clearance_status(self, bag_tag: str) -> Dict[str, Any]:
        """Get clearance status from Customs."""
        data = {
            "bag_tag": bag_tag
        }
        return self.send_message("clearance_status", data)


class AirlineAPIAdapter(IntegrationAdapter):
    """Adapter for Airline API integration."""
    
    def __init__(self, config: IntegrationConfig):
        super().__init__(config)
        
    def get_booking(self, pnr: str) -> Dict[str, Any]:
        """Get booking information from the Airline API."""
        data = {
            "pnr": pnr
        }
        return self.send_message("get_booking", data)
        
    def update_bag_status(self, pnr: str, bag_tag: str, status: str) -> Dict[str, Any]:
        """Update bag status in the Airline API."""
        data = {
            "pnr": pnr,
            "bag_tag": bag_tag,
            "status": status,
            "timestamp": datetime.now().isoformat()
        }
        return self.send_message("update_bag_status", data)


class IATABSMAdapter(IntegrationAdapter):
    """Adapter for IATA Baggage Source Message integration."""
    
    def __init__(self, config: IntegrationConfig):
        super().__init__(config)
        
    def send_bsm(self, bsm_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a Baggage Source Message (BSM)."""
        return self.send_message("bsm", bsm_data)
        
    def send_bpm(self, bpm_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a Baggage Process Message (BPM)."""
        return self.send_message("bpm", bpm_data)
        
    def send_btm(self, btm_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a Baggage Transfer Message (BTM)."""
        return self.send_message("btm", btm_data)


class IntegrationLayer:
    """Integration layer for connecting with external systems."""
    
    def __init__(self):
        self.adapters: Dict[str, IntegrationAdapter] = {}
        self.message_callbacks: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}
        self.logger = logging.getLogger(f"{__name__}.IntegrationLayer")
        
    def add_adapter(self, adapter_id: str, adapter: IntegrationAdapter) -> None:
        """Add an integration adapter."""
        self.adapters[adapter_id] = adapter
        self.logger.info(f"Added adapter {adapter_id} for {adapter.config.name}")
        
    def remove_adapter(self, adapter_id: str) -> bool:
        """Remove an integration adapter."""
        if adapter_id in self.adapters:
            adapter = self.adapters[adapter_id]
            if adapter.status == IntegrationStatus.CONNECTED:
                adapter.disconnect()
            del self.adapters[adapter_id]
            self.logger.info(f"Removed adapter {adapter_id}")
            return True
        return False
        
    def get_adapter(self, adapter_id: str) -> Optional[IntegrationAdapter]:
        """Get an integration adapter."""
        return self.adapters.get(adapter_id)
        
    def connect_all(self) -> Dict[str, bool]:
        """Connect all adapters."""
        results = {}
        for adapter_id, adapter in self.adapters.items():
            results[adapter_id] = adapter.connect()
        return results
        
    def disconnect_all(self) -> None:
        """Disconnect all adapters."""
        for adapter in self.adapters.values():
            if adapter.status == IntegrationStatus.CONNECTED:
                adapter.disconnect()
                
    def register_message_callback(self, message_type: str, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Register a callback for a message type."""
        if message_type not in self.message_callbacks:
            self.message_callbacks[message_type] = []
        self.message_callbacks[message_type].append(callback)
        self.logger.debug(f"Registered callback for message type {message_type}")
        
    def handle_incoming_message(self, adapter_id: str, message_data: str) -> Dict[str, Any]:
        """Handle an incoming message from an adapter."""
        adapter = self.get_adapter(adapter_id)
        if not adapter:
            self.logger.error(f"Adapter {adapter_id} not found")
            return {"success": False, "error": f"Adapter {adapter_id} not found"}
            
        # Process the message
        result = adapter.receive_message(message_data)
        if not result["success"]:
            return result
            
        # Extract message type
        message = result["result"]
        message_type = message.get("type", "unknown")
        
        # Call registered callbacks
        if message_type in self.message_callbacks:
            for callback in self.message_callbacks[message_type]:
                try:
                    callback(message)
                except Exception as e:
                    self.logger.error(f"Error in callback for message type {message_type}: {e}")
                    
        return result
        
    def initialize(self) -> bool:
        """Initialize the integration layer."""
        self.logger.info("Initializing integration layer")
        
        # Create standard adapters
        self._create_standard_adapters()
        
        # Connect all adapters
        results = self.connect_all()
        success = all(results.values())
        
        if success:
            self.logger.info("Integration layer initialized successfully")
        else:
            self.logger.warning("Integration layer initialized with some failures")
            
        return success
        
    def shutdown(self) -> None:
        """Shut down the integration layer."""
        self.logger.info("Shutting down integration layer")
        self.disconnect_all()
        
    def _create_standard_adapters(self) -> None:
        """Create standard adapters for common integrations."""
        # DCS Adapter
        dcs_config = IntegrationConfig(
            integration_type=IntegrationType.DCS,
            name="Airline DCS",
            endpoint_url="https://api.airline-dcs.example.com",
            auth_type="api_key",
            api_key="dummy-api-key",
            message_format="json"
        )
        self.add_adapter("dcs", DCSAdapter(dcs_config))
        
        # AODB Adapter
        aodb_config = IntegrationConfig(
            integration_type=IntegrationType.AODB,
            name="Airport AODB",
            endpoint_url="https://api.airport-aodb.example.com",
            auth_type="basic",
            username="aodb_user",
            password="dummy-password",
            message_format="json"
        )
        self.add_adapter("aodb", AODBAdapter(aodb_config))
        
        # FIDS Adapter
        fids_config = IntegrationConfig(
            integration_type=IntegrationType.FIDS,
            name="Airport FIDS",
            endpoint_url="https://api.airport-fids.example.com",
            auth_type="basic",
            username="fids_user",
            password="dummy-password",
            message_format="json"
        )
        self.add_adapter("fids", FIDSAdapter(fids_config))
        
        # SITA BMS Adapter
        sita_config = IntegrationConfig(
            integration_type=IntegrationType.SITA_BMS,
            name="SITA BMS",
            endpoint_url="https://api.sita-bms.example.com",
            auth_type="oauth",
            oauth_token_url="https://auth.sita-bms.example.com/token",
            client_id="dummy-client-id",
            client_secret="dummy-client-secret",
            message_format="xml"
        )
        self.add_adapter("sita_bms", SITABMSAdapter(sita_config))
        
        # Customs Adapter
        customs_config = IntegrationConfig(
            integration_type=IntegrationType.CUSTOMS,
            name="Customs and Border Protection",
            endpoint_url="https://api.customs.example.com",
            auth_type="oauth",
            oauth_token_url="https://auth.customs.example.com/token",
            client_id="dummy-client-id",
            client_secret="dummy-client-secret",
            message_format="json"
        )
        self.add_adapter("customs", CustomsAdapter(customs_config))
        
        # Airline API Adapter
        airline_config = IntegrationConfig(
            integration_type=IntegrationType.AIRLINE_API,
            name="Airline API",
            endpoint_url="https://api.airline.example.com",
            auth_type="api_key",
            api_key="dummy-api-key",
            message_format="json"
        )
        self.add_adapter("airline_api", AirlineAPIAdapter(airline_config))
        
        # IATA BSM Adapter
        iata_config = IntegrationConfig(
            integration_type=IntegrationType.IATA_BSM,
            name="IATA BSM",
            endpoint_url="https://api.iata-bsm.example.com",
            auth_type="basic",
            username="iata_user",
            password="dummy-password",
            message_format="edifact"
        )
        self.add_adapter("iata_bsm", IATABSMAdapter(iata_config))
        
    # Convenience methods for common operations
    
    def get_flight_info(self, flight_number: str, departure_date: str) -> Dict[str, Any]:
        """Get flight information from the DCS."""
        adapter = self.get_adapter("dcs")
        if not adapter or not isinstance(adapter, DCSAdapter):
            return {"success": False, "error": "DCS adapter not found"}
        return adapter.get_flight_info(flight_number, departure_date)
        
    def update_bag_status(self, bag_tag: str, status: str, location: str) -> Dict[str, Any]:
        """Update bag status in the DCS."""
        adapter = self.get_adapter("dcs")
        if not adapter or not isinstance(adapter, DCSAdapter):
            return {"success": False, "error": "DCS adapter not found"}
        return adapter.update_bag_status(bag_tag, status, location)
        
    def get_flight_schedule(self, date: str) -> Dict[str, Any]:
        """Get flight schedule from the AODB."""
        adapter = self.get_adapter("aodb")
        if not adapter or not isinstance(adapter, AODBAdapter):
            return {"success": False, "error": "AODB adapter not found"}
        return adapter.get_flight_schedule(date)
        
    def update_display(self, display_id: str, content: Dict[str, Any]) -> Dict[str, Any]:
        """Update a display in the FIDS."""
        adapter = self.get_adapter("fids")
        if not adapter or not isinstance(adapter, FIDSAdapter):
            return {"success": False, "error": "FIDS adapter not found"}
        return adapter.update_display(display_id, content)
        
    def send_bsm(self, bag_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send a Baggage Source Message (BSM) to SITA BMS."""
        adapter = self.get_adapter("sita_bms")
        if not adapter or not isinstance(adapter, SITABMSAdapter):
            return {"success": False, "error": "SITA BMS adapter not found"}
        return adapter.send_bsm(bag_data)
        
    def get_clearance_status(self, bag_tag: str) -> Dict[str, Any]:
        """Get clearance status from Customs."""
        adapter = self.get_adapter("customs")
        if not adapter or not isinstance(adapter, CustomsAdapter):
            return {"success": False, "error": "Customs adapter not found"}
        return adapter.get_clearance_status(bag_tag)