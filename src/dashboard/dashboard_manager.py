from typing import Dict, List, Optional, Any, Union, Callable
from datetime import datetime, timedelta
import json
import os
import uuid

from .dashboard_model import Dashboard, DashboardWidget, ChartWidget, TableWidget, MetricWidget
from .data_sources import DashboardDataProvider


class DashboardManager:
    """Manager for creating and handling dashboards."""
    
    def __init__(self, data_directory: str = None):
        """Initialize the dashboard manager.
        
        Args:
            data_directory: Directory for storing dashboard data
        """
        self.dashboards = {}  # Map of dashboard ID to dashboard
        self.widgets = {}  # Map of widget ID to widget
        self.data_sources = {}  # Map of data source name to data source function
        self.data_directory = data_directory
        
        # Create data directory if it doesn't exist
        if self.data_directory and not os.path.exists(self.data_directory):
            os.makedirs(self.data_directory)
    
    def create_dashboard(self, name: str, description: str = "", layout: Dict[str, Any] = None) -> Dashboard:
        """Create a new dashboard.
        
        Args:
            name: Dashboard name
            description: Dashboard description
            layout: Layout configuration
            
        Returns:
            The created dashboard
        """
        dashboard = Dashboard(name=name, description=description, layout=layout)
        self.dashboards[dashboard.id] = dashboard
        return dashboard
    
    def get_dashboard(self, dashboard_id: str) -> Optional[Dashboard]:
        """Get a dashboard by ID.
        
        Args:
            dashboard_id: ID of the dashboard
            
        Returns:
            Dashboard if found, None otherwise
        """
        dashboard = self.dashboards.get(dashboard_id)
        if dashboard:
            dashboard.record_access()
        return dashboard
    
    def get_dashboards(self) -> List[Dashboard]:
        """Get all dashboards.
        
        Returns:
            List of all dashboards
        """
        return list(self.dashboards.values())
    
    def delete_dashboard(self, dashboard_id: str) -> bool:
        """Delete a dashboard.
        
        Args:
            dashboard_id: ID of the dashboard to delete
            
        Returns:
            True if deleted, False if not found
        """
        if dashboard_id in self.dashboards:
            # Remove all widgets in the dashboard
            dashboard = self.dashboards[dashboard_id]
            for widget_id in list(dashboard.widgets.keys()):
                if widget_id in self.widgets:
                    del self.widgets[widget_id]
            
            # Remove the dashboard
            del self.dashboards[dashboard_id]
            return True
        return False
    
    def create_chart_widget(self, 
                           title: str,
                           chart_type: str,
                           position: Dict[str, int] = None,
                           size: Dict[str, int] = None,
                           refresh_interval: int = 60,
                           data_source: str = None) -> ChartWidget:
        """Create a chart widget.
        
        Args:
            title: Widget title
            chart_type: Type of chart
            position: Position on dashboard
            size: Size of widget
            refresh_interval: Data refresh interval in seconds
            data_source: Source of the widget's data
            
        Returns:
            The created chart widget
        """
        widget = ChartWidget(
            title=title,
            chart_type=chart_type,
            position=position,
            size=size,
            refresh_interval=refresh_interval,
            data_source=data_source
        )
        self.widgets[widget.id] = widget
        return widget
    
    def create_table_widget(self, 
                           title: str,
                           columns: List[Dict[str, Any]],
                           position: Dict[str, int] = None,
                           size: Dict[str, int] = None,
                           refresh_interval: int = 60,
                           data_source: str = None) -> TableWidget:
        """Create a table widget.
        
        Args:
            title: Widget title
            columns: List of column configurations
            position: Position on dashboard
            size: Size of widget
            refresh_interval: Data refresh interval in seconds
            data_source: Source of the widget's data
            
        Returns:
            The created table widget
        """
        widget = TableWidget(
            title=title,
            columns=columns,
            position=position,
            size=size,
            refresh_interval=refresh_interval,
            data_source=data_source
        )
        self.widgets[widget.id] = widget
        return widget
    
    def create_metric_widget(self, 
                            title: str,
                            metric_name: str,
                            position: Dict[str, int] = None,
                            size: Dict[str, int] = None,
                            refresh_interval: int = 60,
                            data_source: str = None) -> MetricWidget:
        """Create a metric widget.
        
        Args:
            title: Widget title
            metric_name: Name of the metric
            position: Position on dashboard
            size: Size of widget
            refresh_interval: Data refresh interval in seconds
            data_source: Source of the widget's data
            
        Returns:
            The created metric widget
        """
        widget = MetricWidget(
            title=title,
            metric_name=metric_name,
            position=position,
            size=size,
            refresh_interval=refresh_interval,
            data_source=data_source
        )
        self.widgets[widget.id] = widget
        return widget
    
    def get_widget(self, widget_id: str) -> Optional[DashboardWidget]:
        """Get a widget by ID.
        
        Args:
            widget_id: ID of the widget
            
        Returns:
            Widget if found, None otherwise
        """
        return self.widgets.get(widget_id)
    
    def delete_widget(self, widget_id: str) -> bool:
        """Delete a widget.
        
        Args:
            widget_id: ID of the widget to delete
            
        Returns:
            True if deleted, False if not found
        """
        if widget_id in self.widgets:
            # Remove from any dashboards
            for dashboard in self.dashboards.values():
                dashboard.remove_widget(widget_id)
            
            # Remove the widget
            del self.widgets[widget_id]
            return True
        return False
    
    def add_widget_to_dashboard(self, dashboard_id: str, widget_id: str) -> bool:
        """Add a widget to a dashboard.
        
        Args:
            dashboard_id: ID of the dashboard
            widget_id: ID of the widget
            
        Returns:
            True if added, False if dashboard or widget not found
        """
        dashboard = self.dashboards.get(dashboard_id)
        widget = self.widgets.get(widget_id)
        
        if dashboard and widget:
            dashboard.add_widget(widget)
            return True
        return False
    
    def remove_widget_from_dashboard(self, dashboard_id: str, widget_id: str) -> bool:
        """Remove a widget from a dashboard.
        
        Args:
            dashboard_id: ID of the dashboard
            widget_id: ID of the widget
            
        Returns:
            True if removed, False if dashboard or widget not found
        """
        dashboard = self.dashboards.get(dashboard_id)
        
        if dashboard:
            return dashboard.remove_widget(widget_id)
        return False
    
    def register_data_source(self, name: str, source_func: Callable) -> None:
        """Register a data source function.
        
        Args:
            name: Name of the data source
            source_func: Function that returns data for the source
        """
        self.data_sources[name] = source_func
    
    def refresh_widget_data(self, widget_id: str) -> bool:
        """Refresh data for a widget.
        
        Args:
            widget_id: ID of the widget
            
        Returns:
            True if refreshed, False if widget not found or no data source
        """
        widget = self.widgets.get(widget_id)
        
        if not widget or not widget.data_source or widget.data_source not in self.data_sources:
            return False
        
        try:
            # Get data from the source
            data_provider = self.data_sources[widget.data_source]
            if isinstance(data_provider, DashboardDataProvider):
                data = data_provider.get_data(widget.data_source, widget.metric_name)
            else:
                data = data_provider(widget)
            
            # Update widget data
            widget.update_data(data)
            return True
        except Exception as e:
            print(f"Error getting data for widget {widget_id} from source {widget.data_source}: {e}")
            # Set error state in widget data
            widget.data["error"] = f"Failed to load data: {str(e)}"
            widget.last_data_refresh = datetime.now()
            return False
    
    def refresh_dashboard_data(self, dashboard_id: str) -> int:
        """Refresh data for all widgets in a dashboard.
        
        Args:
            dashboard_id: ID of the dashboard
            
        Returns:
            Number of widgets refreshed
        """
        dashboard = self.dashboards.get(dashboard_id)
        
        if not dashboard:
            return 0
        
        count = 0
        for widget_id in dashboard.widgets:
            try:
                if self.refresh_widget_data(widget_id):
                    count += 1
            except Exception as e:
                print(f"Error refreshing widget {widget_id}: {e}")
                # Continue with other widgets even if one fails
                continue
        
        return count
    
    def refresh_all_data(self) -> int:
        """Refresh data for all widgets that need refreshing.
        
        Returns:
            Number of widgets refreshed
        """
        count = 0
        for widget in self.widgets.values():
            if widget.needs_refresh() and self.refresh_widget_data(widget.id):
                count += 1
        
        return count
    
    def save_dashboards(self) -> bool:
        """Save all dashboards to disk.
        
        Returns:
            True if saved, False if no data directory
        """
        if not self.data_directory:
            return False
        
        # Save dashboards
        dashboards_data = {}
        for dashboard_id, dashboard in self.dashboards.items():
            dashboards_data[dashboard_id] = dashboard.to_dict()
        
        with open(os.path.join(self.data_directory, "dashboards.json"), "w") as f:
            json.dump(dashboards_data, f, indent=2)
        
        # Save widgets
        widgets_data = {}
        for widget_id, widget in self.widgets.items():
            widgets_data[widget_id] = widget.to_dict()
        
        with open(os.path.join(self.data_directory, "widgets.json"), "w") as f:
            json.dump(widgets_data, f, indent=2)
        
        return True
    
    def load_dashboards(self) -> bool:
        """Load dashboards from disk.
        
        Returns:
            True if loaded, False if no data directory or files not found
        """
        if not self.data_directory:
            return False
        
        widgets_path = os.path.join(self.data_directory, "widgets.json")
        dashboards_path = os.path.join(self.data_directory, "dashboards.json")
        
        if not os.path.exists(widgets_path) or not os.path.exists(dashboards_path):
            return False
        
        # Load widgets
        with open(widgets_path, "r") as f:
            widgets_data = json.load(f)
        
        self.widgets = {}
        for widget_id, widget_data in widgets_data.items():
            widget_type = widget_data["widget_type"]
            
            if widget_type == "chart":
                widget = ChartWidget.from_dict(widget_data)
            elif widget_type == "table":
                widget = TableWidget.from_dict(widget_data)
            elif widget_type == "metric":
                widget = MetricWidget.from_dict(widget_data)
            else:
                widget = DashboardWidget.from_dict(widget_data)
            
            self.widgets[widget_id] = widget
        
        # Load dashboards
        with open(dashboards_path, "r") as f:
            dashboards_data = json.load(f)
        
        self.dashboards = {}
        for dashboard_id, dashboard_data in dashboards_data.items():
            dashboard = Dashboard.from_dict(dashboard_data, self.widgets)
            self.dashboards[dashboard_id] = dashboard
        
        return True


class AirportOperationsDashboard:
    """Specialized dashboard for airport operations."""
    
    def __init__(self, dashboard_manager: DashboardManager):
        """Initialize the airport operations dashboard.
        
        Args:
            dashboard_manager: Dashboard manager to use
        """
        self.dashboard_manager = dashboard_manager
        self.dashboard = None
    
    def create_default_dashboard(self) -> Dashboard:
        """Create a default airport operations dashboard.
        
        Returns:
            The created dashboard
        """
        # Create the dashboard
        self.dashboard = self.dashboard_manager.create_dashboard(
            name="Airport Operations Overview",
            description="Real-time overview of airport operations",
            layout={"columns": 12, "row_height": 100}
        )
        
        # Create passenger flow metrics
        self._create_passenger_metrics()
        
        # Create flight status table
        self._create_flight_status_table()
        
        # Create security checkpoint metrics
        self._create_security_metrics()
        
        # Create baggage handling metrics
        self._create_baggage_metrics()
        
        # Create resource utilization chart
        self._create_resource_utilization_chart()
        
        return self.dashboard
    
    def _create_passenger_metrics(self) -> None:
        """Create passenger flow metrics."""
        # Passengers per hour
        passengers_per_hour = self.dashboard_manager.create_metric_widget(
            title="Passengers Per Hour",
            metric_name="passengers_per_hour",
            position={"x": 0, "y": 0},
            size={"width": 3, "height": 2},
            refresh_interval=60,
            data_source="passenger_flow_data"
        )
        passengers_per_hour.set_display_options({
            "suffix": " pax/hr",
            "decimal_places": 0,
            "color_coding": True
        })
        passengers_per_hour.add_threshold(1000, "green")
        passengers_per_hour.add_threshold(2000, "yellow")
        passengers_per_hour.add_threshold(3000, "red")
        
        # Check-in queue length
        checkin_queue = self.dashboard_manager.create_metric_widget(
            title="Check-in Queue Length",
            metric_name="checkin_queue_length",
            position={"x": 3, "y": 0},
            size={"width": 3, "height": 2},
            refresh_interval=30,
            data_source="queue_length_data"
        )
        checkin_queue.set_display_options({
            "suffix": " passengers",
            "decimal_places": 0,
            "color_coding": True
        })
        checkin_queue.add_threshold(20, "green")
        checkin_queue.add_threshold(50, "yellow")
        checkin_queue.add_threshold(100, "red")
        
        # Security queue length
        security_queue = self.dashboard_manager.create_metric_widget(
            title="Security Queue Length",
            metric_name="security_queue_length",
            position={"x": 6, "y": 0},
            size={"width": 3, "height": 2},
            refresh_interval=30,
            data_source="queue_length_data"
        )
        security_queue.set_display_options({
            "suffix": " passengers",
            "decimal_places": 0,
            "color_coding": True
        })
        security_queue.add_threshold(15, "green")
        security_queue.add_threshold(30, "yellow")
        security_queue.add_threshold(60, "red")
        
        # Average wait time
        wait_time = self.dashboard_manager.create_metric_widget(
            title="Avg Security Wait Time",
            metric_name="security_wait_time",
            position={"x": 9, "y": 0},
            size={"width": 3, "height": 2},
            refresh_interval=60,
            data_source="queue_length_data"
        )
        wait_time.set_display_options({
            "suffix": " min",
            "decimal_places": 1,
            "color_coding": True
        })
        wait_time.add_threshold(5, "green")
        wait_time.add_threshold(10, "yellow")
        wait_time.add_threshold(15, "red")
        
        # Add widgets to dashboard
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, passengers_per_hour.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, checkin_queue.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, security_queue.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, wait_time.id)
    
    def _create_flight_status_table(self) -> None:
        """Create flight status table."""
        columns = [
            {"field": "flight_number", "headerName": "Flight", "width": 100},
            {"field": "airline", "headerName": "Airline", "width": 150},
            {"field": "destination", "headerName": "Destination", "width": 150},
            {"field": "scheduled_time", "headerName": "Scheduled", "width": 120},
            {"field": "estimated_time", "headerName": "Estimated", "width": 120},
            {"field": "status", "headerName": "Status", "width": 120},
            {"field": "gate", "headerName": "Gate", "width": 80}
        ]
        
        flight_table = self.dashboard_manager.create_table_widget(
            title="Upcoming Departures",
            columns=columns,
            position={"x": 0, "y": 2},
            size={"width": 12, "height": 4},
            refresh_interval=60,
            data_source="flight_data"
        )
        
        # Add widget to dashboard
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, flight_table.id)
    
    def _create_security_metrics(self) -> None:
        """Create security checkpoint metrics."""
        # Open lanes
        open_lanes = self.dashboard_manager.create_metric_widget(
            title="Open Security Lanes",
            metric_name="open_security_lanes",
            position={"x": 0, "y": 6},
            size={"width": 3, "height": 2},
            refresh_interval=60,
            data_source="security_checkpoint_data"
        )
        open_lanes.set_display_options({
            "suffix": " lanes",
            "decimal_places": 0,
            "color_coding": True
        })
        open_lanes.add_threshold(3, "red")
        open_lanes.add_threshold(5, "yellow")
        open_lanes.add_threshold(8, "green")
        
        # Throughput
        throughput = self.dashboard_manager.create_metric_widget(
            title="Security Throughput",
            metric_name="security_throughput",
            position={"x": 3, "y": 6},
            size={"width": 3, "height": 2},
            refresh_interval=60,
            data_source="security_checkpoint_data"
        )
        throughput.set_display_options({
            "suffix": " pax/hr",
            "decimal_places": 0,
            "color_coding": True
        })
        throughput.add_threshold(300, "red")
        throughput.add_threshold(500, "yellow")
        throughput.add_threshold(700, "green")
        
        # Staffing level
        staffing = self.dashboard_manager.create_metric_widget(
            title="Security Staffing Level",
            metric_name="security_staffing",
            position={"x": 6, "y": 6},
            size={"width": 3, "height": 2},
            refresh_interval=300,
            data_source="security_checkpoint_data"
        )
        staffing.set_display_options({
            "suffix": "%",
            "decimal_places": 0,
            "color_coding": True
        })
        staffing.add_threshold(70, "red")
        staffing.add_threshold(85, "yellow")
        staffing.add_threshold(95, "green")
        
        # Alarm rate
        alarm_rate = self.dashboard_manager.create_metric_widget(
            title="Security Alarm Rate",
            metric_name="security_alarm_rate",
            position={"x": 9, "y": 6},
            size={"width": 3, "height": 2},
            refresh_interval=300,
            data_source="security_checkpoint_data"
        )
        alarm_rate.set_display_options({
            "suffix": "%",
            "decimal_places": 1,
            "color_coding": True
        })
        alarm_rate.add_threshold(3, "green")
        alarm_rate.add_threshold(5, "yellow")
        alarm_rate.add_threshold(8, "red")
        
        # Add widgets to dashboard
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, open_lanes.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, throughput.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, staffing.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, alarm_rate.id)
    
    def _create_baggage_metrics(self) -> None:
        """Create baggage handling metrics."""
        # Baggage throughput
        baggage_throughput = self.dashboard_manager.create_metric_widget(
            title="Baggage Throughput",
            metric_name="baggage_throughput",
            position={"x": 0, "y": 8},
            size={"width": 3, "height": 2},
            refresh_interval=60,
            data_source="baggage_handling_data"
        )
        baggage_throughput.set_display_options({
            "suffix": " bags/hr",
            "decimal_places": 0,
            "color_coding": True
        })
        baggage_throughput.add_threshold(500, "red")
        baggage_throughput.add_threshold(800, "yellow")
        baggage_throughput.add_threshold(1000, "green")
        
        # Mishandled bags
        mishandled = self.dashboard_manager.create_metric_widget(
            title="Mishandled Bags Today",
            metric_name="mishandled_bags",
            position={"x": 3, "y": 8},
            size={"width": 3, "height": 2},
            refresh_interval=300,
            data_source="baggage_handling_data"
        )
        mishandled.set_display_options({
            "suffix": " bags",
            "decimal_places": 0,
            "color_coding": True
        })
        mishandled.add_threshold(5, "green")
        mishandled.add_threshold(15, "yellow")
        mishandled.add_threshold(30, "red")
        
        # Average delivery time
        delivery_time = self.dashboard_manager.create_metric_widget(
            title="Avg Bag Delivery Time",
            metric_name="bag_delivery_time",
            position={"x": 6, "y": 8},
            size={"width": 3, "height": 2},
            refresh_interval=300,
            data_source="baggage_handling_data"
        )
        delivery_time.set_display_options({
            "suffix": " min",
            "decimal_places": 1,
            "color_coding": True
        })
        delivery_time.add_threshold(15, "green")
        delivery_time.add_threshold(20, "yellow")
        delivery_time.add_threshold(25, "red")
        
        # System uptime
        uptime = self.dashboard_manager.create_metric_widget(
            title="Baggage System Uptime",
            metric_name="baggage_system_uptime",
            position={"x": 9, "y": 8},
            size={"width": 3, "height": 2},
            refresh_interval=300,
            data_source="baggage_handling_data"
        )
        uptime.set_display_options({
            "suffix": "%",
            "decimal_places": 2,
            "color_coding": True
        })
        uptime.add_threshold(99.5, "green")
        uptime.add_threshold(99.0, "yellow")
        uptime.add_threshold(98.0, "red")
        
        # Add widgets to dashboard
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, baggage_throughput.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, mishandled.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, delivery_time.id)
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, uptime.id)
    
    def _create_resource_utilization_chart(self) -> None:
        """Create resource utilization chart."""
        resource_chart = self.dashboard_manager.create_chart_widget(
            title="Resource Utilization",
            chart_type="bar",
            position={"x": 0, "y": 10},
            size={"width": 12, "height": 4},
            refresh_interval=300,
            data_source="resource_utilization_data"
        )
        
        resource_chart.set_axes(
            x_axis={"title": "Resource Type", "type": "category"},
            y_axis={"title": "Utilization %", "min": 0, "max": 100}
        )
        
        resource_chart.add_series({
            "name": "Current Utilization",
            "color": "#4285F4"
        })
        
        # Add widget to dashboard
        self.dashboard_manager.add_widget_to_dashboard(self.dashboard.id, resource_chart.id)
    
    def register_data_sources(self) -> None:
        """Register data sources for the dashboard."""
        # Register passenger flow data source
        self.dashboard_manager.register_data_source(
            "passenger_flow_data",
            self._get_passenger_flow_data
        )
        
        # Register queue length data source
        self.dashboard_manager.register_data_source(
            "queue_length_data",
            self._get_queue_length_data
        )
        
        # Register flight data source
        self.dashboard_manager.register_data_source(
            "flight_data",
            self._get_flight_data
        )
        
        # Register security checkpoint data source
        self.dashboard_manager.register_data_source(
            "security_checkpoint_data",
            self._get_security_checkpoint_data
        )
        
        # Register baggage handling data source
        self.dashboard_manager.register_data_source(
            "baggage_handling_data",
            self._get_baggage_handling_data
        )
        
        # Register resource utilization data source
        self.dashboard_manager.register_data_source(
            "resource_utilization_data",
            self._get_resource_utilization_data
        )
    
    def _get_passenger_flow_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get passenger flow data.
        
        Args:
            widget: Widget requesting the data
            
        Returns:
            Data for the widget
        """
        # In a real implementation, this would fetch data from the passenger flow system
        # For now, return sample data
        if widget.config["metric_name"] == "passengers_per_hour":
            return {"value": 1850, "previous_value": 1720}
        
        return {"value": 0}
    
    def _get_queue_length_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get queue length data.
        
        Args:
            widget: Widget requesting the data
            
        Returns:
            Data for the widget
        """
        # In a real implementation, this would fetch data from the queue management system
        # For now, return sample data
        if widget.config["metric_name"] == "checkin_queue_length":
            return {"value": 35, "previous_value": 42}
        elif widget.config["metric_name"] == "security_queue_length":
            return {"value": 28, "previous_value": 22}
        elif widget.config["metric_name"] == "security_wait_time":
            return {"value": 8.5, "previous_value": 7.2}
        
        return {"value": 0}
    
    def _get_flight_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get flight data.
        
        Args:
            widget: Widget requesting the data
            
        Returns:
            Data for the widget
        """
        # In a real implementation, this would fetch data from the flight management system
        # For now, return sample data
        now = datetime.now()
        
        return {
            "rows": [
                {
                    "id": 1,
                    "flight_number": "AA123",
                    "airline": "American Airlines",
                    "destination": "New York (JFK)",
                    "scheduled_time": (now + timedelta(minutes=30)).strftime("%H:%M"),
                    "estimated_time": (now + timedelta(minutes=35)).strftime("%H:%M"),
                    "status": "Boarding",
                    "gate": "A12"
                },
                {
                    "id": 2,
                    "flight_number": "DL456",
                    "airline": "Delta Airlines",
                    "destination": "Atlanta (ATL)",
                    "scheduled_time": (now + timedelta(minutes=45)).strftime("%H:%M"),
                    "estimated_time": (now + timedelta(minutes=45)).strftime("%H:%M"),
                    "status": "On Time",
                    "gate": "B5"
                },
                {
                    "id": 3,
                    "flight_number": "UA789",
                    "airline": "United Airlines",
                    "destination": "Chicago (ORD)",
                    "scheduled_time": (now + timedelta(minutes=60)).strftime("%H:%M"),
                    "estimated_time": (now + timedelta(minutes=75)).strftime("%H:%M"),
                    "status": "Delayed",
                    "gate": "C8"
                },
                {
                    "id": 4,
                    "flight_number": "WN234",
                    "airline": "Southwest Airlines",
                    "destination": "Denver (DEN)",
                    "scheduled_time": (now + timedelta(minutes=90)).strftime("%H:%M"),
                    "estimated_time": (now + timedelta(minutes=90)).strftime("%H:%M"),
                    "status": "On Time",
                    "gate": "D3"
                },
                {
                    "id": 5,
                    "flight_number": "B6567",
                    "airline": "JetBlue",
                    "destination": "Boston (BOS)",
                    "scheduled_time": (now + timedelta(minutes=120)).strftime("%H:%M"),
                    "estimated_time": (now + timedelta(minutes=120)).strftime("%H:%M"),
                    "status": "On Time",
                    "gate": "A4"
                }
            ]
        }
    
    def _get_security_checkpoint_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get security checkpoint data.
        
        Args:
            widget: Widget requesting the data
            
        Returns:
            Data for the widget
        """
        # In a real implementation, this would fetch data from the security checkpoint system
        # For now, return sample data
        if widget.config["metric_name"] == "open_security_lanes":
            return {"value": 6, "previous_value": 5}
        elif widget.config["metric_name"] == "security_throughput":
            return {"value": 620, "previous_value": 580}
        elif widget.config["metric_name"] == "security_staffing":
            return {"value": 88, "previous_value": 92}
        elif widget.config["metric_name"] == "security_alarm_rate":
            return {"value": 4.2, "previous_value": 3.8}
        
        return {"value": 0}
    
    def _get_baggage_handling_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get baggage handling data.
        
        Args:
            widget: Widget requesting the data
            
        Returns:
            Data for the widget
        """
        # In a real implementation, this would fetch data from the baggage handling system
        # For now, return sample data
        if widget.config["metric_name"] == "baggage_throughput":
            return {"value": 950, "previous_value": 920}
        elif widget.config["metric_name"] == "mishandled_bags":
            return {"value": 12, "previous_value": 15}
        elif widget.config["metric_name"] == "bag_delivery_time":
            return {"value": 17.5, "previous_value": 18.2}
        elif widget.config["metric_name"] == "baggage_system_uptime":
            return {"value": 99.87, "previous_value": 99.92}
        
        return {"value": 0}
    
    def _get_resource_utilization_data(self, widget: DashboardWidget) -> Dict[str, Any]:
        """Get resource utilization data.
        
        Args:
            widget: Widget requesting the data
            
        Returns:
            Data for the widget
        """
        # In a real implementation, this would fetch data from the resource allocation system
        # For now, return sample data
        return {
            "categories": ["Gates", "Check-in", "Security", "Baggage", "Staff", "Vehicles"],
            "series": [
                {
                    "name": "Current Utilization",
                    "data": [85, 72, 88, 65, 78, 45]
                }
            ]
        }