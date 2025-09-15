from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, field
import logging
import json
from datetime import datetime, timedelta
import uuid
import threading
import time
from enum import Enum, auto

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class UIType(Enum):
    """Types of user interfaces."""
    WEB_DASHBOARD = auto()
    MOBILE_APP = auto()
    KIOSK = auto()
    DISPLAY_BOARD = auto()
    OPERATOR_CONSOLE = auto()
    ADMIN_PANEL = auto()


class AccessLevel(Enum):
    """Access levels for user interfaces."""
    PUBLIC = auto()  # Passenger-facing interfaces
    OPERATOR = auto()  # Airport staff interfaces
    SUPERVISOR = auto()  # Supervisor interfaces
    ADMIN = auto()  # Administrator interfaces
    SYSTEM = auto()  # System-level interfaces


@dataclass
class UIConfig:
    """Configuration for a user interface."""
    ui_type: UIType
    name: str
    access_level: AccessLevel
    endpoint: str
    refresh_interval_seconds: int = 30
    enabled: bool = True
    theme: str = "light"  # light, dark
    language: str = "en"  # ISO 639-1 language code
    custom_settings: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DashboardWidget:
    """Widget for a dashboard."""
    widget_id: str
    widget_type: str  # chart, table, map, status, kpi, alert
    title: str
    data_source: str
    refresh_interval_seconds: int = 30
    size: Dict[str, int] = field(default_factory=lambda: {"width": 1, "height": 1})
    position: Dict[str, int] = field(default_factory=lambda: {"x": 0, "y": 0})
    config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Dashboard:
    """Dashboard configuration."""
    dashboard_id: str
    name: str
    description: str = ""
    widgets: List[DashboardWidget] = field(default_factory=list)
    layout: str = "grid"  # grid, free
    access_level: AccessLevel = AccessLevel.OPERATOR


@dataclass
class NotificationConfig:
    """Configuration for notifications."""
    enabled: bool = True
    channels: List[str] = field(default_factory=lambda: ["web", "email"])
    severity_threshold: str = "warning"  # info, warning, error, critical
    grouping_enabled: bool = True
    grouping_interval_seconds: int = 300
    custom_settings: Dict[str, Any] = field(default_factory=dict)


class WebDashboard:
    """Web dashboard interface."""
    
    def __init__(self, config: UIConfig):
        self.config = config
        self.dashboards: Dict[str, Dashboard] = {}
        self.data_providers: Dict[str, Callable[[], Dict[str, Any]]] = {}
        self.event_handlers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._refresh_thread = None
        self._stop_refresh = threading.Event()
        
    def add_dashboard(self, dashboard: Dashboard) -> None:
        """Add a dashboard."""
        self.dashboards[dashboard.dashboard_id] = dashboard
        self.logger.info(f"Added dashboard {dashboard.name} ({dashboard.dashboard_id})")
        
    def remove_dashboard(self, dashboard_id: str) -> bool:
        """Remove a dashboard."""
        if dashboard_id in self.dashboards:
            del self.dashboards[dashboard_id]
            self.logger.info(f"Removed dashboard {dashboard_id}")
            return True
        return False
        
    def get_dashboard(self, dashboard_id: str) -> Optional[Dashboard]:
        """Get a dashboard."""
        return self.dashboards.get(dashboard_id)
        
    def register_data_provider(self, source_id: str, provider: Callable[[], Dict[str, Any]]) -> None:
        """Register a data provider for a data source."""
        self.data_providers[source_id] = provider
        self.logger.debug(f"Registered data provider for {source_id}")
        
    def register_event_handler(self, event_type: str, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Register an event handler."""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(handler)
        self.logger.debug(f"Registered event handler for {event_type}")
        
    def handle_event(self, event_type: str, event_data: Dict[str, Any]) -> None:
        """Handle an event."""
        if event_type in self.event_handlers:
            for handler in self.event_handlers[event_type]:
                try:
                    handler(event_data)
                except Exception as e:
                    self.logger.error(f"Error in event handler for {event_type}: {e}")
                    
    def get_widget_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get data for a widget."""
        if widget.data_source in self.data_providers:
            try:
                return self.data_providers[widget.data_source]()
            except Exception as e:
                self.logger.error(f"Error getting data for widget {widget.widget_id}: {e}")
                return {"error": str(e)}
        else:
            self.logger.warning(f"No data provider for {widget.data_source}")
            return {"error": f"No data provider for {widget.data_source}"}
            
    def get_dashboard_data(self, dashboard_id: str) -> Dict[str, Any]:
        """Get data for a dashboard."""
        dashboard = self.get_dashboard(dashboard_id)
        if not dashboard:
            return {"error": f"Dashboard {dashboard_id} not found"}
            
        result = {
            "dashboard_id": dashboard.dashboard_id,
            "name": dashboard.name,
            "description": dashboard.description,
            "widgets": []
        }
        
        for widget in dashboard.widgets:
            widget_data = {
                "widget_id": widget.widget_id,
                "widget_type": widget.widget_type,
                "title": widget.title,
                "data": self.get_widget_data(widget),
                "size": widget.size,
                "position": widget.position,
                "config": widget.config
            }
            result["widgets"].append(widget_data)
            
        return result
        
    def start(self) -> None:
        """Start the dashboard."""
        self.logger.info(f"Starting web dashboard {self.config.name}")
        self._stop_refresh.clear()
        self._refresh_thread = threading.Thread(
            target=self._refresh_loop,
            daemon=True
        )
        self._refresh_thread.start()
        
    def stop(self) -> None:
        """Stop the dashboard."""
        self.logger.info(f"Stopping web dashboard {self.config.name}")
        self._stop_refresh.set()
        if self._refresh_thread and self._refresh_thread.is_alive():
            self._refresh_thread.join(timeout=2.0)
            
    def _refresh_loop(self) -> None:
        """Refresh loop for the dashboard."""
        while not self._stop_refresh.is_set():
            try:
                # Refresh dashboard data
                self._refresh_data()
            except Exception as e:
                self.logger.error(f"Error refreshing dashboard data: {e}")
                
            # Sleep until next refresh
            self._stop_refresh.wait(self.config.refresh_interval_seconds)
            
    def _refresh_data(self) -> None:
        """Refresh dashboard data."""
        # In a real implementation, this would update the dashboard data
        # For simulation, we'll just log it
        self.logger.debug(f"Refreshed dashboard data for {self.config.name}")


class MobileApp:
    """Mobile app interface."""
    
    def __init__(self, config: UIConfig):
        self.config = config
        self.notification_config = NotificationConfig()
        self.data_providers: Dict[str, Callable[[], Dict[str, Any]]] = {}
        self.event_handlers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
    def register_data_provider(self, source_id: str, provider: Callable[[], Dict[str, Any]]) -> None:
        """Register a data provider for a data source."""
        self.data_providers[source_id] = provider
        self.logger.debug(f"Registered data provider for {source_id}")
        
    def register_event_handler(self, event_type: str, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Register an event handler."""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(handler)
        self.logger.debug(f"Registered event handler for {event_type}")
        
    def handle_event(self, event_type: str, event_data: Dict[str, Any]) -> None:
        """Handle an event."""
        if event_type in self.event_handlers:
            for handler in self.event_handlers[event_type]:
                try:
                    handler(event_data)
                except Exception as e:
                    self.logger.error(f"Error in event handler for {event_type}: {e}")
                    
    def get_data(self, source_id: str) -> Dict[str, Any]:
        """Get data from a data source."""
        if source_id in self.data_providers:
            try:
                return self.data_providers[source_id]()
            except Exception as e:
                self.logger.error(f"Error getting data for {source_id}: {e}")
                return {"error": str(e)}
        else:
            self.logger.warning(f"No data provider for {source_id}")
            return {"error": f"No data provider for {source_id}"}
            
    def send_notification(self, user_id: str, notification: Dict[str, Any]) -> bool:
        """Send a notification to a user."""
        if not self.notification_config.enabled:
            return False
            
        # Check severity threshold
        severity = notification.get("severity", "info")
        thresholds = {"info": 0, "warning": 1, "error": 2, "critical": 3}
        if thresholds.get(severity, 0) < thresholds.get(self.notification_config.severity_threshold, 0):
            return False
            
        # In a real implementation, this would send a notification to the user
        # For simulation, we'll just log it
        self.logger.info(f"Sent notification to user {user_id}: {notification['title']}")
        return True
        
    def get_bag_status(self, bag_tag: str) -> Dict[str, Any]:
        """Get the status of a bag."""
        # In a real implementation, this would get the status from the database
        # For simulation, we'll just return a dummy status
        return {
            "bag_tag": bag_tag,
            "status": "SORTED",
            "last_event": {
                "type": "EDS_EXIT",
                "time": datetime.now().isoformat(),
                "location": "T3-EDS-2"
            },
            "eta": (datetime.now() + timedelta(minutes=15)).isoformat()
        }
        
    def configure_notifications(self, config: NotificationConfig) -> None:
        """Configure notifications."""
        self.notification_config = config
        self.logger.info(f"Configured notifications for {self.config.name}")


class Kiosk:
    """Kiosk interface."""
    
    def __init__(self, config: UIConfig):
        self.config = config
        self.data_providers: Dict[str, Callable[[], Dict[str, Any]]] = {}
        self.event_handlers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
    def register_data_provider(self, source_id: str, provider: Callable[[], Dict[str, Any]]) -> None:
        """Register a data provider for a data source."""
        self.data_providers[source_id] = provider
        self.logger.debug(f"Registered data provider for {source_id}")
        
    def register_event_handler(self, event_type: str, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Register an event handler."""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(handler)
        self.logger.debug(f"Registered event handler for {event_type}")
        
    def handle_event(self, event_type: str, event_data: Dict[str, Any]) -> None:
        """Handle an event."""
        if event_type in self.event_handlers:
            for handler in self.event_handlers[event_type]:
                try:
                    handler(event_data)
                except Exception as e:
                    self.logger.error(f"Error in event handler for {event_type}: {e}")
                    
    def get_data(self, source_id: str) -> Dict[str, Any]:
        """Get data from a data source."""
        if source_id in self.data_providers:
            try:
                return self.data_providers[source_id]()
            except Exception as e:
                self.logger.error(f"Error getting data for {source_id}: {e}")
                return {"error": str(e)}
        else:
            self.logger.warning(f"No data provider for {source_id}")
            return {"error": f"No data provider for {source_id}"}
            
    def print_bag_tag(self, bag_data: Dict[str, Any]) -> Dict[str, Any]:
        """Print a bag tag."""
        # In a real implementation, this would print a bag tag
        # For simulation, we'll just log it
        self.logger.info(f"Printed bag tag for {bag_data.get('pnr', 'unknown')}")
        return {
            "success": True,
            "tag_id": f"TAG{uuid.uuid4().hex[:6]}",
            "print_time": datetime.now().isoformat()
        }
        
    def scan_boarding_pass(self, scan_data: str) -> Dict[str, Any]:
        """Scan a boarding pass."""
        # In a real implementation, this would scan a boarding pass
        # For simulation, we'll just parse the scan data
        try:
            # Simulate parsing a boarding pass barcode
            parts = scan_data.split('|')
            if len(parts) < 3:
                return {"success": False, "error": "Invalid boarding pass format"}
                
            return {
                "success": True,
                "pnr": parts[0],
                "passenger_name": parts[1],
                "flight_number": parts[2],
                "scan_time": datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Error scanning boarding pass: {e}")
            return {"success": False, "error": str(e)}


class DisplayBoard:
    """Display board interface."""
    
    def __init__(self, config: UIConfig):
        self.config = config
        self.content: Dict[str, Any] = {}
        self.data_providers: Dict[str, Callable[[], Dict[str, Any]]] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._refresh_thread = None
        self._stop_refresh = threading.Event()
        
    def register_data_provider(self, source_id: str, provider: Callable[[], Dict[str, Any]]) -> None:
        """Register a data provider for a data source."""
        self.data_providers[source_id] = provider
        self.logger.debug(f"Registered data provider for {source_id}")
        
    def update_content(self, content: Dict[str, Any]) -> None:
        """Update the display content."""
        self.content = content
        self.logger.debug(f"Updated content for {self.config.name}")
        
    def get_content(self) -> Dict[str, Any]:
        """Get the current display content."""
        return self.content
        
    def start(self) -> None:
        """Start the display board."""
        self.logger.info(f"Starting display board {self.config.name}")
        self._stop_refresh.clear()
        self._refresh_thread = threading.Thread(
            target=self._refresh_loop,
            daemon=True
        )
        self._refresh_thread.start()
        
    def stop(self) -> None:
        """Stop the display board."""
        self.logger.info(f"Stopping display board {self.config.name}")
        self._stop_refresh.set()
        if self._refresh_thread and self._refresh_thread.is_alive():
            self._refresh_thread.join(timeout=2.0)
            
    def _refresh_loop(self) -> None:
        """Refresh loop for the display board."""
        while not self._stop_refresh.is_set():
            try:
                # Refresh display data
                self._refresh_data()
            except Exception as e:
                self.logger.error(f"Error refreshing display data: {e}")
                
            # Sleep until next refresh
            self._stop_refresh.wait(self.config.refresh_interval_seconds)
            
    def _refresh_data(self) -> None:
        """Refresh display data."""
        # In a real implementation, this would update the display data
        # For simulation, we'll just log it
        self.logger.debug(f"Refreshed display data for {self.config.name}")


class OperatorConsole:
    """Operator console interface."""
    
    def __init__(self, config: UIConfig):
        self.config = config
        self.dashboards: Dict[str, Dashboard] = {}
        self.data_providers: Dict[str, Callable[[], Dict[str, Any]]] = {}
        self.command_handlers: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._refresh_thread = None
        self._stop_refresh = threading.Event()
        
    def add_dashboard(self, dashboard: Dashboard) -> None:
        """Add a dashboard."""
        self.dashboards[dashboard.dashboard_id] = dashboard
        self.logger.info(f"Added dashboard {dashboard.name} ({dashboard.dashboard_id})")
        
    def remove_dashboard(self, dashboard_id: str) -> bool:
        """Remove a dashboard."""
        if dashboard_id in self.dashboards:
            del self.dashboards[dashboard_id]
            self.logger.info(f"Removed dashboard {dashboard_id}")
            return True
        return False
        
    def get_dashboard(self, dashboard_id: str) -> Optional[Dashboard]:
        """Get a dashboard."""
        return self.dashboards.get(dashboard_id)
        
    def register_data_provider(self, source_id: str, provider: Callable[[], Dict[str, Any]]) -> None:
        """Register a data provider for a data source."""
        self.data_providers[source_id] = provider
        self.logger.debug(f"Registered data provider for {source_id}")
        
    def register_command_handler(self, command: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        """Register a command handler."""
        self.command_handlers[command] = handler
        self.logger.debug(f"Registered command handler for {command}")
        
    def execute_command(self, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a command."""
        if command in self.command_handlers:
            try:
                return self.command_handlers[command](params)
            except Exception as e:
                self.logger.error(f"Error executing command {command}: {e}")
                return {"success": False, "error": str(e)}
        else:
            self.logger.warning(f"No handler for command {command}")
            return {"success": False, "error": f"Unknown command: {command}"}
            
    def get_widget_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get data for a widget."""
        if widget.data_source in self.data_providers:
            try:
                return self.data_providers[widget.data_source]()
            except Exception as e:
                self.logger.error(f"Error getting data for widget {widget.widget_id}: {e}")
                return {"error": str(e)}
        else:
            self.logger.warning(f"No data provider for {widget.data_source}")
            return {"error": f"No data provider for {widget.data_source}"}
            
    def get_dashboard_data(self, dashboard_id: str) -> Dict[str, Any]:
        """Get data for a dashboard."""
        dashboard = self.get_dashboard(dashboard_id)
        if not dashboard:
            return {"error": f"Dashboard {dashboard_id} not found"}
            
        result = {
            "dashboard_id": dashboard.dashboard_id,
            "name": dashboard.name,
            "description": dashboard.description,
            "widgets": []
        }
        
        for widget in dashboard.widgets:
            widget_data = {
                "widget_id": widget.widget_id,
                "widget_type": widget.widget_type,
                "title": widget.title,
                "data": self.get_widget_data(widget),
                "size": widget.size,
                "position": widget.position,
                "config": widget.config
            }
            result["widgets"].append(widget_data)
            
        return result
        
    def start(self) -> None:
        """Start the operator console."""
        self.logger.info(f"Starting operator console {self.config.name}")
        self._stop_refresh.clear()
        self._refresh_thread = threading.Thread(
            target=self._refresh_loop,
            daemon=True
        )
        self._refresh_thread.start()
        
    def stop(self) -> None:
        """Stop the operator console."""
        self.logger.info(f"Stopping operator console {self.config.name}")
        self._stop_refresh.set()
        if self._refresh_thread and self._refresh_thread.is_alive():
            self._refresh_thread.join(timeout=2.0)
            
    def _refresh_loop(self) -> None:
        """Refresh loop for the operator console."""
        while not self._stop_refresh.is_set():
            try:
                # Refresh dashboard data
                self._refresh_data()
            except Exception as e:
                self.logger.error(f"Error refreshing dashboard data: {e}")
                
            # Sleep until next refresh
            self._stop_refresh.wait(self.config.refresh_interval_seconds)
            
    def _refresh_data(self) -> None:
        """Refresh dashboard data."""
        # In a real implementation, this would update the dashboard data
        # For simulation, we'll just log it
        self.logger.debug(f"Refreshed dashboard data for {self.config.name}")


class AdminPanel:
    """Administrator panel interface."""
    
    def __init__(self, config: UIConfig):
        self.config = config
        self.dashboards: Dict[str, Dashboard] = {}
        self.data_providers: Dict[str, Callable[[], Dict[str, Any]]] = {}
        self.command_handlers: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._refresh_thread = None
        self._stop_refresh = threading.Event()
        
    def add_dashboard(self, dashboard: Dashboard) -> None:
        """Add a dashboard."""
        self.dashboards[dashboard.dashboard_id] = dashboard
        self.logger.info(f"Added dashboard {dashboard.name} ({dashboard.dashboard_id})")
        
    def remove_dashboard(self, dashboard_id: str) -> bool:
        """Remove a dashboard."""
        if dashboard_id in self.dashboards:
            del self.dashboards[dashboard_id]
            self.logger.info(f"Removed dashboard {dashboard_id}")
            return True
        return False
        
    def get_dashboard(self, dashboard_id: str) -> Optional[Dashboard]:
        """Get a dashboard."""
        return self.dashboards.get(dashboard_id)
        
    def register_data_provider(self, source_id: str, provider: Callable[[], Dict[str, Any]]) -> None:
        """Register a data provider for a data source."""
        self.data_providers[source_id] = provider
        self.logger.debug(f"Registered data provider for {source_id}")
        
    def register_command_handler(self, command: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        """Register a command handler."""
        self.command_handlers[command] = handler
        self.logger.debug(f"Registered command handler for {command}")
        
    def execute_command(self, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a command."""
        if command in self.command_handlers:
            try:
                return self.command_handlers[command](params)
            except Exception as e:
                self.logger.error(f"Error executing command {command}: {e}")
                return {"success": False, "error": str(e)}
        else:
            self.logger.warning(f"No handler for command {command}")
            return {"success": False, "error": f"Unknown command: {command}"}
            
    def get_widget_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get data for a widget."""
        if widget.data_source in self.data_providers:
            try:
                return self.data_providers[widget.data_source]()
            except Exception as e:
                self.logger.error(f"Error getting data for widget {widget.widget_id}: {e}")
                return {"error": str(e)}
        else:
            self.logger.warning(f"No data provider for {widget.data_source}")
            return {"error": f"No data provider for {widget.data_source}"}
            
    def get_dashboard_data(self, dashboard_id: str) -> Dict[str, Any]:
        """Get data for a dashboard."""
        dashboard = self.get_dashboard(dashboard_id)
        if not dashboard:
            return {"error": f"Dashboard {dashboard_id} not found"}
            
        result = {
            "dashboard_id": dashboard.dashboard_id,
            "name": dashboard.name,
            "description": dashboard.description,
            "widgets": []
        }
        
        for widget in dashboard.widgets:
            widget_data = {
                "widget_id": widget.widget_id,
                "widget_type": widget.widget_type,
                "title": widget.title,
                "data": self.get_widget_data(widget),
                "size": widget.size,
                "position": widget.position,
                "config": widget.config
            }
            result["widgets"].append(widget_data)
            
        return result
        
    def start(self) -> None:
        """Start the admin panel."""
        self.logger.info(f"Starting admin panel {self.config.name}")
        self._stop_refresh.clear()
        self._refresh_thread = threading.Thread(
            target=self._refresh_loop,
            daemon=True
        )
        self._refresh_thread.start()
        
    def stop(self) -> None:
        """Stop the admin panel."""
        self.logger.info(f"Stopping admin panel {self.config.name}")
        self._stop_refresh.set()
        if self._refresh_thread and self._refresh_thread.is_alive():
            self._refresh_thread.join(timeout=2.0)
            
    def _refresh_loop(self) -> None:
        """Refresh loop for the admin panel."""
        while not self._stop_refresh.is_set():
            try:
                # Refresh dashboard data
                self._refresh_data()
            except Exception as e:
                self.logger.error(f"Error refreshing dashboard data: {e}")
                
            # Sleep until next refresh
            self._stop_refresh.wait(self.config.refresh_interval_seconds)
            
    def _refresh_data(self) -> None:
        """Refresh dashboard data."""
        # In a real implementation, this would update the dashboard data
        # For simulation, we'll just log it
        self.logger.debug(f"Refreshed dashboard data for {self.config.name}")
        
    def update_system_config(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Update system configuration."""
        # In a real implementation, this would update the system configuration
        # For simulation, we'll just log it
        self.logger.info(f"Updated system configuration: {json.dumps(config)}")
        return {"success": True}
        
    def get_system_metrics(self) -> Dict[str, Any]:
        """Get system metrics."""
        # In a real implementation, this would get system metrics
        # For simulation, we'll just return dummy metrics
        return {
            "cpu_usage": 45.2,
            "memory_usage": 67.8,
            "disk_usage": 32.1,
            "network_throughput": 12.5,
            "active_connections": 24,
            "uptime_seconds": 86400
        }
        
    def get_user_list(self) -> List[Dict[str, Any]]:
        """Get list of users."""
        # In a real implementation, this would get the list of users
        # For simulation, we'll just return dummy users
        return [
            {"id": "user1", "name": "Admin User", "role": "admin", "last_login": "2023-08-25T10:15:00Z"},
            {"id": "user2", "name": "Operator 1", "role": "operator", "last_login": "2023-08-25T09:30:00Z"},
            {"id": "user3", "name": "Supervisor", "role": "supervisor", "last_login": "2023-08-25T08:45:00Z"}
        ]


class PresentationLayer:
    """Presentation layer for user interfaces."""
    
    def __init__(self):
        self.interfaces: Dict[str, Union[WebDashboard, MobileApp, Kiosk, DisplayBoard, OperatorConsole, AdminPanel]] = {}
        self.dashboards: Dict[str, Dashboard] = {}
        self.data_providers: Dict[str, Callable[[], Dict[str, Any]]] = {}
        self.event_handlers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}
        self.command_handlers: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
        self.logger = logging.getLogger(f"{__name__}.PresentationLayer")
        
    def add_interface(self, interface_id: str, interface: Union[WebDashboard, MobileApp, Kiosk, DisplayBoard, OperatorConsole, AdminPanel]) -> None:
        """Add a user interface."""
        self.interfaces[interface_id] = interface
        self.logger.info(f"Added interface {interface_id}")
        
    def remove_interface(self, interface_id: str) -> bool:
        """Remove a user interface."""
        if interface_id in self.interfaces:
            interface = self.interfaces[interface_id]
            if hasattr(interface, "stop") and callable(interface.stop):
                interface.stop()
            del self.interfaces[interface_id]
            self.logger.info(f"Removed interface {interface_id}")
            return True
        return False
        
    def get_interface(self, interface_id: str) -> Optional[Union[WebDashboard, MobileApp, Kiosk, DisplayBoard, OperatorConsole, AdminPanel]]:
        """Get a user interface."""
        return self.interfaces.get(interface_id)
        
    def add_dashboard(self, dashboard: Dashboard) -> None:
        """Add a dashboard."""
        self.dashboards[dashboard.dashboard_id] = dashboard
        self.logger.info(f"Added dashboard {dashboard.name} ({dashboard.dashboard_id})")
        
        # Add to relevant interfaces
        for interface in self.interfaces.values():
            if hasattr(interface, "add_dashboard") and callable(interface.add_dashboard):
                if interface.config.access_level.value >= dashboard.access_level.value:
                    interface.add_dashboard(dashboard)
                    
    def register_data_provider(self, source_id: str, provider: Callable[[], Dict[str, Any]]) -> None:
        """Register a data provider for a data source."""
        self.data_providers[source_id] = provider
        self.logger.debug(f"Registered data provider for {source_id}")
        
        # Register with all interfaces
        for interface in self.interfaces.values():
            if hasattr(interface, "register_data_provider") and callable(interface.register_data_provider):
                interface.register_data_provider(source_id, provider)
                
    def register_event_handler(self, event_type: str, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Register an event handler."""
        if event_type not in self.event_handlers:
            self.event_handlers[event_type] = []
        self.event_handlers[event_type].append(handler)
        self.logger.debug(f"Registered event handler for {event_type}")
        
        # Register with relevant interfaces
        for interface in self.interfaces.values():
            if hasattr(interface, "register_event_handler") and callable(interface.register_event_handler):
                interface.register_event_handler(event_type, handler)
                
    def register_command_handler(self, command: str, handler: Callable[[Dict[str, Any]], Dict[str, Any]]) -> None:
        """Register a command handler."""
        self.command_handlers[command] = handler
        self.logger.debug(f"Registered command handler for {command}")
        
        # Register with relevant interfaces
        for interface in self.interfaces.values():
            if hasattr(interface, "register_command_handler") and callable(interface.register_command_handler):
                interface.register_command_handler(command, handler)
                
    def handle_event(self, event_type: str, event_data: Dict[str, Any]) -> None:
        """Handle an event."""
        if event_type in self.event_handlers:
            for handler in self.event_handlers[event_type]:
                try:
                    handler(event_data)
                except Exception as e:
                    self.logger.error(f"Error in event handler for {event_type}: {e}")
                    
        # Forward to all interfaces
        for interface in self.interfaces.values():
            if hasattr(interface, "handle_event") and callable(interface.handle_event):
                interface.handle_event(event_type, event_data)
                
    def execute_command(self, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a command."""
        if command in self.command_handlers:
            try:
                return self.command_handlers[command](params)
            except Exception as e:
                self.logger.error(f"Error executing command {command}: {e}")
                return {"success": False, "error": str(e)}
        else:
            self.logger.warning(f"No handler for command {command}")
            return {"success": False, "error": f"Unknown command: {command}"}
            
    def initialize(self) -> bool:
        """Initialize the presentation layer."""
        self.logger.info("Initializing presentation layer")
        
        # Create standard interfaces
        self._create_standard_interfaces()
        
        # Create standard dashboards
        self._create_standard_dashboards()
        
        # Register standard data providers
        self._register_standard_data_providers()
        
        # Register standard command handlers
        self._register_standard_command_handlers()
        
        # Start interfaces
        for interface in self.interfaces.values():
            if hasattr(interface, "start") and callable(interface.start):
                interface.start()
                
        self.logger.info("Presentation layer initialized successfully")
        return True
        
    def shutdown(self) -> None:
        """Shut down the presentation layer."""
        self.logger.info("Shutting down presentation layer")
        
        # Stop all interfaces
        for interface in self.interfaces.values():
            if hasattr(interface, "stop") and callable(interface.stop):
                interface.stop()
                
        self.logger.info("Presentation layer shut down")
        
    def _create_standard_interfaces(self) -> None:
        """Create standard interfaces."""
        # Web Dashboard
        web_config = UIConfig(
            ui_type=UIType.WEB_DASHBOARD,
            name="BHS Dashboard",
            access_level=AccessLevel.OPERATOR,
            endpoint="/dashboard",
            refresh_interval_seconds=30
        )
        self.add_interface("web_dashboard", WebDashboard(web_config))
        
        # Mobile App
        mobile_config = UIConfig(
            ui_type=UIType.MOBILE_APP,
            name="BHS Mobile App",
            access_level=AccessLevel.PUBLIC,
            endpoint="/mobile-api",
            refresh_interval_seconds=60
        )
        self.add_interface("mobile_app", MobileApp(mobile_config))
        
        # Kiosk
        kiosk_config = UIConfig(
            ui_type=UIType.KIOSK,
            name="BHS Kiosk",
            access_level=AccessLevel.PUBLIC,
            endpoint="/kiosk",
            refresh_interval_seconds=30
        )
        self.add_interface("kiosk", Kiosk(kiosk_config))
        
        # Display Board
        display_config = UIConfig(
            ui_type=UIType.DISPLAY_BOARD,
            name="BHS Display Board",
            access_level=AccessLevel.PUBLIC,
            endpoint="/display",
            refresh_interval_seconds=30
        )
        self.add_interface("display_board", DisplayBoard(display_config))
        
        # Operator Console
        operator_config = UIConfig(
            ui_type=UIType.OPERATOR_CONSOLE,
            name="BHS Operator Console",
            access_level=AccessLevel.OPERATOR,
            endpoint="/operator",
            refresh_interval_seconds=10
        )
        self.add_interface("operator_console", OperatorConsole(operator_config))
        
        # Admin Panel
        admin_config = UIConfig(
            ui_type=UIType.ADMIN_PANEL,
            name="BHS Admin Panel",
            access_level=AccessLevel.ADMIN,
            endpoint="/admin",
            refresh_interval_seconds=30
        )
        self.add_interface("admin_panel", AdminPanel(admin_config))
        
    def _create_standard_dashboards(self) -> None:
        """Create standard dashboards."""
        # System Overview Dashboard
        system_dashboard = Dashboard(
            dashboard_id="system_overview",
            name="System Overview",
            description="Overview of the baggage handling system",
            access_level=AccessLevel.OPERATOR
        )
        
        # Add widgets to system dashboard
        system_dashboard.widgets.append(
            DashboardWidget(
                widget_id="system_status",
                widget_type="status",
                title="System Status",
                data_source="system_status",
                size={"width": 2, "height": 1},
                position={"x": 0, "y": 0}
            )
        )
        
        system_dashboard.widgets.append(
            DashboardWidget(
                widget_id="throughput_chart",
                widget_type="chart",
                title="System Throughput",
                data_source="system_throughput",
                size={"width": 4, "height": 2},
                position={"x": 2, "y": 0},
                config={"chart_type": "line", "time_range": "1h"}
            )
        )
        
        system_dashboard.widgets.append(
            DashboardWidget(
                widget_id="device_status",
                widget_type="table",
                title="Device Status",
                data_source="device_status",
                size={"width": 6, "height": 3},
                position={"x": 0, "y": 2}
            )
        )
        
        self.add_dashboard(system_dashboard)
        
        # Flight Dashboard
        flight_dashboard = Dashboard(
            dashboard_id="flight_dashboard",
            name="Flight Dashboard",
            description="Flight information and baggage status",
            access_level=AccessLevel.OPERATOR
        )
        
        # Add widgets to flight dashboard
        flight_dashboard.widgets.append(
            DashboardWidget(
                widget_id="flight_table",
                widget_type="table",
                title="Flight Information",
                data_source="flight_info",
                size={"width": 6, "height": 3},
                position={"x": 0, "y": 0}
            )
        )
        
        flight_dashboard.widgets.append(
            DashboardWidget(
                widget_id="baggage_by_flight",
                widget_type="chart",
                title="Baggage by Flight",
                data_source="baggage_by_flight",
                size={"width": 3, "height": 2},
                position={"x": 0, "y": 3},
                config={"chart_type": "bar"}
            )
        )
        
        flight_dashboard.widgets.append(
            DashboardWidget(
                widget_id="transfer_status",
                widget_type="chart",
                title="Transfer Status",
                data_source="transfer_status",
                size={"width": 3, "height": 2},
                position={"x": 3, "y": 3},
                config={"chart_type": "pie"}
            )
        )
        
        self.add_dashboard(flight_dashboard)
        
        # Maintenance Dashboard
        maintenance_dashboard = Dashboard(
            dashboard_id="maintenance_dashboard",
            name="Maintenance Dashboard",
            description="System maintenance and alerts",
            access_level=AccessLevel.SUPERVISOR
        )
        
        # Add widgets to maintenance dashboard
        maintenance_dashboard.widgets.append(
            DashboardWidget(
                widget_id="alerts_table",
                widget_type="table",
                title="Active Alerts",
                data_source="active_alerts",
                size={"width": 6, "height": 2},
                position={"x": 0, "y": 0}
            )
        )
        
        maintenance_dashboard.widgets.append(
            DashboardWidget(
                widget_id="maintenance_schedule",
                widget_type="table",
                title="Maintenance Schedule",
                data_source="maintenance_schedule",
                size={"width": 6, "height": 2},
                position={"x": 0, "y": 2}
            )
        )
        
        maintenance_dashboard.widgets.append(
            DashboardWidget(
                widget_id="predictive_maintenance",
                widget_type="chart",
                title="Predictive Maintenance",
                data_source="predictive_maintenance",
                size={"width": 6, "height": 2},
                position={"x": 0, "y": 4},
                config={"chart_type": "heatmap"}
            )
        )
        
        self.add_dashboard(maintenance_dashboard)
        
    def _register_standard_data_providers(self) -> None:
        """Register standard data providers."""
        # System Status
        def get_system_status():
            # In a real implementation, this would get the system status
            # For simulation, we'll just return a dummy status
            return {
                "status": "operational",
                "uptime": "3d 12h 45m",
                "active_devices": 42,
                "total_devices": 45,
                "last_updated": datetime.now().isoformat()
            }
        self.register_data_provider("system_status", get_system_status)
        
        # System Throughput
        def get_system_throughput():
            # In a real implementation, this would get the system throughput
            # For simulation, we'll just return dummy data
            now = datetime.now()
            data = []
            for i in range(60):
                timestamp = (now - timedelta(minutes=i)).isoformat()
                data.append({
                    "timestamp": timestamp,
                    "bags_per_minute": 50 + (i % 20),
                    "read_rate": 0.95 + (i % 10) * 0.005
                })
            return {"data": data}
        self.register_data_provider("system_throughput", get_system_throughput)
        
        # Device Status
        def get_device_status():
            # In a real implementation, this would get the device status
            # For simulation, we'll just return dummy data
            return {
                "data": [
                    {"id": "ATR1", "type": "ATR", "status": "operational", "read_rate": 0.98, "last_event": "2023-08-25T10:15:00Z"},
                    {"id": "EDS1", "type": "EDS", "status": "operational", "alarm_rate": 0.05, "last_event": "2023-08-25T10:14:30Z"},
                    {"id": "SORTER1", "type": "SORTER", "status": "warning", "throughput": 45, "last_event": "2023-08-25T10:13:45Z"},
                    {"id": "CONV1", "type": "CONVEYOR", "status": "operational", "speed": 0.5, "last_event": "2023-08-25T10:15:10Z"},
                    {"id": "DIVERTER1", "type": "DIVERTER", "status": "operational", "position": "right", "last_event": "2023-08-25T10:14:55Z"}
                ]
            }
        self.register_data_provider("device_status", get_device_status)
        
        # Flight Information
        def get_flight_info():
            # In a real implementation, this would get the flight information
            # For simulation, we'll just return dummy data
            return {
                "data": [
                    {"flight": "AI101", "origin": "DEL", "destination": "BLR", "departure": "2023-08-25T11:30:00Z", "status": "BOARDING", "bags": 120, "loaded": 78},
                    {"flight": "AI202", "origin": "DEL", "destination": "BOM", "departure": "2023-08-25T12:15:00Z", "status": "SCHEDULED", "bags": 95, "loaded": 0},
                    {"flight": "AI303", "origin": "DEL", "destination": "MAA", "departure": "2023-08-25T13:00:00Z", "status": "SCHEDULED", "bags": 110, "loaded": 0},
                    {"flight": "AI404", "origin": "DEL", "destination": "HYD", "departure": "2023-08-25T10:45:00Z", "status": "DEPARTED", "bags": 85, "loaded": 85},
                    {"flight": "AI505", "origin": "DEL", "destination": "CCU", "departure": "2023-08-25T14:30:00Z", "status": "SCHEDULED", "bags": 100, "loaded": 0}
                ]
            }
        self.register_data_provider("flight_info", get_flight_info)
        
        # Baggage by Flight
        def get_baggage_by_flight():
            # In a real implementation, this would get the baggage by flight
            # For simulation, we'll just return dummy data
            return {
                "data": [
                    {"flight": "AI101", "total": 120, "loaded": 78, "in_system": 42},
                    {"flight": "AI202", "total": 95, "loaded": 0, "in_system": 65},
                    {"flight": "AI303", "total": 110, "loaded": 0, "in_system": 45},
                    {"flight": "AI404", "total": 85, "loaded": 85, "in_system": 0},
                    {"flight": "AI505", "total": 100, "loaded": 0, "in_system": 20}
                ]
            }
        self.register_data_provider("baggage_by_flight", get_baggage_by_flight)
        
        # Transfer Status
        def get_transfer_status():
            # In a real implementation, this would get the transfer status
            # For simulation, we'll just return dummy data
            return {
                "data": [
                    {"status": "On Time", "count": 45},
                    {"status": "At Risk", "count": 12},
                    {"status": "Missed", "count": 3},
                    {"status": "Completed", "count": 78}
                ]
            }
        self.register_data_provider("transfer_status", get_transfer_status)
        
        # Active Alerts
        def get_active_alerts():
            # In a real implementation, this would get the active alerts
            # For simulation, we'll just return dummy data
            return {
                "data": [
                    {"id": "ALT001", "device": "SORTER1", "type": "warning", "message": "High motor current", "time": "2023-08-25T10:05:00Z"},
                    {"id": "ALT002", "device": "EDS2", "type": "error", "message": "Communication timeout", "time": "2023-08-25T09:55:00Z"},
                    {"id": "ALT003", "device": "CONV3", "type": "warning", "message": "Slow belt speed", "time": "2023-08-25T10:10:00Z"}
                ]
            }
        self.register_data_provider("active_alerts", get_active_alerts)
        
        # Maintenance Schedule
        def get_maintenance_schedule():
            # In a real implementation, this would get the maintenance schedule
            # For simulation, we'll just return dummy data
            return {
                "data": [
                    {"id": "MAINT001", "device": "SORTER1", "type": "Preventive", "scheduled": "2023-08-26T02:00:00Z", "duration": "2h"},
                    {"id": "MAINT002", "device": "EDS1", "type": "Calibration", "scheduled": "2023-08-27T01:30:00Z", "duration": "1h"},
                    {"id": "MAINT003", "device": "CONV2", "type": "Repair", "scheduled": "2023-08-25T23:00:00Z", "duration": "3h"}
                ]
            }
        self.register_data_provider("maintenance_schedule", get_maintenance_schedule)
        
        # Predictive Maintenance
        def get_predictive_maintenance():
            # In a real implementation, this would get the predictive maintenance data
            # For simulation, we'll just return dummy data
            return {
                "data": [
                    {"device": "SORTER1", "component": "Motor", "failure_probability": 0.15, "estimated_time": "30d"},
                    {"device": "SORTER1", "component": "Belt", "failure_probability": 0.05, "estimated_time": "90d"},
                    {"device": "EDS1", "component": "X-Ray Tube", "failure_probability": 0.25, "estimated_time": "15d"},
                    {"device": "CONV2", "component": "Roller", "failure_probability": 0.35, "estimated_time": "10d"},
                    {"device": "DIVERTER1", "component": "Actuator", "failure_probability": 0.10, "estimated_time": "45d"}
                ]
            }
        self.register_data_provider("predictive_maintenance", get_predictive_maintenance)
        
    def _register_standard_command_handlers(self) -> None:
        """Register standard command handlers."""
        # Restart Device
        def restart_device(params):
            device_id = params.get("device_id")
            if not device_id:
                return {"success": False, "error": "Missing device_id parameter"}
                
            # In a real implementation, this would restart the device
            # For simulation, we'll just log it
            self.logger.info(f"Restarting device {device_id}")
            return {"success": True, "message": f"Device {device_id} restarted successfully"}
        self.register_command_handler("restart_device", restart_device)
        
        # Update Routing Policy
        def update_routing_policy(params):
            policy_id = params.get("policy_id")
            policy_data = params.get("policy_data")
            if not policy_id or not policy_data:
                return {"success": False, "error": "Missing policy_id or policy_data parameter"}
                
            # In a real implementation, this would update the routing policy
            # For simulation, we'll just log it
            self.logger.info(f"Updating routing policy {policy_id}")
            return {"success": True, "message": f"Routing policy {policy_id} updated successfully"}
        self.register_command_handler("update_routing_policy", update_routing_policy)
        
        # Manual Reroute
        def manual_reroute(params):
            bag_id = params.get("bag_id")
            destination = params.get("destination")
            if not bag_id or not destination:
                return {"success": False, "error": "Missing bag_id or destination parameter"}
                
            # In a real implementation, this would reroute the bag
            # For simulation, we'll just log it
            self.logger.info(f"Manually rerouting bag {bag_id} to {destination}")
            return {"success": True, "message": f"Bag {bag_id} rerouted to {destination} successfully"}
        self.register_command_handler("manual_reroute", manual_reroute)
        
        # Override ETA
        def override_eta(params):
            bag_id = params.get("bag_id")
            new_eta = params.get("new_eta")
            if not bag_id or not new_eta:
                return {"success": False, "error": "Missing bag_id or new_eta parameter"}
                
            # In a real implementation, this would override the ETA
            # For simulation, we'll just log it
            self.logger.info(f"Overriding ETA for bag {bag_id} to {new_eta}")
            return {"success": True, "message": f"ETA for bag {bag_id} overridden to {new_eta} successfully"}
        self.register_command_handler("override_eta", override_eta)