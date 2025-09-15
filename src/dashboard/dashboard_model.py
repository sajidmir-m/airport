from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
import uuid


class DashboardWidget:
    """Base class for all dashboard widgets."""
    
    def __init__(self, 
                 title: str,
                 widget_type: str,
                 position: Dict[str, int] = None,
                 size: Dict[str, int] = None,
                 refresh_interval: int = 60,  # seconds
                 data_source: str = None,
                 metric_name: str = None):
        """Initialize a dashboard widget.
        
        Args:
            title: Widget title
            widget_type: Type of widget (chart, table, metric, etc.)
            position: Position on dashboard {x, y}
            size: Size of widget {width, height}
            refresh_interval: Data refresh interval in seconds
            data_source: Source of the widget's data
        """
        self.id = str(uuid.uuid4())
        self.title = title
        self.widget_type = widget_type
        self.position = position or {"x": 0, "y": 0}
        self.size = size or {"width": 4, "height": 4}
        self.refresh_interval = refresh_interval
        self.data_source = data_source
        self.metric_name = metric_name
        self.created_at = datetime.now()
        self.last_updated = self.created_at
        self.last_data_refresh = None
        self.config = {}
        self.data = {}
    
    def update_config(self, config: Dict[str, Any]) -> None:
        """Update widget configuration.
        
        Args:
            config: New configuration dictionary
        """
        self.config.update(config)
        self.last_updated = datetime.now()
    
    def update_data(self, data: Dict[str, Any]) -> None:
        """Update widget data.
        
        Args:
            data: New data dictionary
        """
        self.data = data
        self.last_data_refresh = datetime.now()
    
    def needs_refresh(self) -> bool:
        """Check if the widget needs a data refresh.
        
        Returns:
            True if refresh is needed, False otherwise
        """
        if not self.last_data_refresh:
            return True
        
        elapsed = (datetime.now() - self.last_data_refresh).total_seconds()
        return elapsed >= self.refresh_interval
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the widget to a dictionary.
        
        Returns:
            Dictionary representation of the widget
        """
        return {
            "id": self.id,
            "title": self.title,
            "widget_type": self.widget_type,
            "position": self.position,
            "size": self.size,
            "refresh_interval": self.refresh_interval,
            "data_source": self.data_source,
            "metric_name": self.metric_name,
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat(),
            "last_data_refresh": self.last_data_refresh.isoformat() if self.last_data_refresh else None,
            "config": self.config,
            "data": self.data
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DashboardWidget':
        """Create a DashboardWidget from a dictionary.
        
        Args:
            data: Dictionary representation of the widget
            
        Returns:
            DashboardWidget object
        """
        widget = cls(
            title=data["title"],
            widget_type=data["widget_type"],
            position=data["position"],
            size=data["size"],
            refresh_interval=data["refresh_interval"],
            data_source=data["data_source"],
            metric_name=data.get("metric_name")
        )
        
        widget.id = data["id"]
        widget.created_at = datetime.fromisoformat(data["created_at"])
        widget.last_updated = datetime.fromisoformat(data["last_updated"])
        
        if data["last_data_refresh"]:
            widget.last_data_refresh = datetime.fromisoformat(data["last_data_refresh"])
        
        widget.config = data["config"]
        widget.data = data["data"]
        
        return widget


class ChartWidget(DashboardWidget):
    """Widget for displaying charts."""
    
    def __init__(self, 
                 title: str,
                 chart_type: str,
                 position: Dict[str, int] = None,
                 size: Dict[str, int] = None,
                 refresh_interval: int = 60,
                 data_source: str = None):
        """Initialize a chart widget.
        
        Args:
            title: Widget title
            chart_type: Type of chart (line, bar, pie, etc.)
            position: Position on dashboard {x, y}
            size: Size of widget {width, height}
            refresh_interval: Data refresh interval in seconds
            data_source: Source of the widget's data
        """
        super().__init__(
            title=title,
            widget_type="chart",
            position=position,
            size=size,
            refresh_interval=refresh_interval,
            data_source=data_source
        )
        
        self.config["chart_type"] = chart_type
        self.config["x_axis"] = {}
        self.config["y_axis"] = {}
        self.config["series"] = []
        self.config["legend"] = {"show": True, "position": "bottom"}
    
    def set_axes(self, 
                x_axis: Dict[str, Any],
                y_axis: Dict[str, Any]) -> None:
        """Set chart axes configuration.
        
        Args:
            x_axis: X-axis configuration
            y_axis: Y-axis configuration
        """
        self.config["x_axis"] = x_axis
        self.config["y_axis"] = y_axis
        self.last_updated = datetime.now()
    
    def add_series(self, series: Dict[str, Any]) -> None:
        """Add a data series to the chart.
        
        Args:
            series: Series configuration
        """
        self.config["series"].append(series)
        self.last_updated = datetime.now()
    
    def update_series(self, index: int, series: Dict[str, Any]) -> bool:
        """Update a data series in the chart.
        
        Args:
            index: Index of the series to update
            series: New series configuration
            
        Returns:
            True if updated, False if index out of range
        """
        if 0 <= index < len(self.config["series"]):
            self.config["series"][index] = series
            self.last_updated = datetime.now()
            return True
        return False
    
    def remove_series(self, index: int) -> bool:
        """Remove a data series from the chart.
        
        Args:
            index: Index of the series to remove
            
        Returns:
            True if removed, False if index out of range
        """
        if 0 <= index < len(self.config["series"]):
            self.config["series"].pop(index)
            self.last_updated = datetime.now()
            return True
        return False


class TableWidget(DashboardWidget):
    """Widget for displaying tabular data."""
    
    def __init__(self, 
                 title: str,
                 columns: List[Dict[str, Any]],
                 position: Dict[str, int] = None,
                 size: Dict[str, int] = None,
                 refresh_interval: int = 60,
                 data_source: str = None):
        """Initialize a table widget.
        
        Args:
            title: Widget title
            columns: List of column configurations
            position: Position on dashboard {x, y}
            size: Size of widget {width, height}
            refresh_interval: Data refresh interval in seconds
            data_source: Source of the widget's data
        """
        super().__init__(
            title=title,
            widget_type="table",
            position=position,
            size=size,
            refresh_interval=refresh_interval,
            data_source=data_source
        )
        
        self.config["columns"] = columns
        self.config["pagination"] = {"enabled": True, "page_size": 10}
        self.config["sorting"] = {"enabled": True, "default_column": None}
        self.config["filtering"] = {"enabled": False}
        self.data["rows"] = []
    
    def add_column(self, column: Dict[str, Any]) -> None:
        """Add a column to the table.
        
        Args:
            column: Column configuration
        """
        self.config["columns"].append(column)
        self.last_updated = datetime.now()
    
    def update_column(self, index: int, column: Dict[str, Any]) -> bool:
        """Update a column in the table.
        
        Args:
            index: Index of the column to update
            column: New column configuration
            
        Returns:
            True if updated, False if index out of range
        """
        if 0 <= index < len(self.config["columns"]):
            self.config["columns"][index] = column
            self.last_updated = datetime.now()
            return True
        return False
    
    def remove_column(self, index: int) -> bool:
        """Remove a column from the table.
        
        Args:
            index: Index of the column to remove
            
        Returns:
            True if removed, False if index out of range
        """
        if 0 <= index < len(self.config["columns"]):
            self.config["columns"].pop(index)
            self.last_updated = datetime.now()
            return True
        return False
    
    def set_rows(self, rows: List[Dict[str, Any]]) -> None:
        """Set the table rows.
        
        Args:
            rows: List of row data
        """
        self.data["rows"] = rows
        self.last_data_refresh = datetime.now()


class MetricWidget(DashboardWidget):
    """Widget for displaying a single metric or KPI."""
    
    def __init__(self, 
                 title: str,
                 metric_name: str,
                 position: Dict[str, int] = None,
                 size: Dict[str, int] = None,
                 refresh_interval: int = 60,
                 data_source: str = None):
        """Initialize a metric widget.
        
        Args:
            title: Widget title
            metric_name: Name of the metric
            position: Position on dashboard {x, y}
            size: Size of widget {width, height}
            refresh_interval: Data refresh interval in seconds
            data_source: Source of the widget's data
        """
        super().__init__(
            title=title,
            widget_type="metric",
            position=position,
            size=size,
            refresh_interval=refresh_interval,
            data_source=data_source
        )
        
        self.config["metric_name"] = metric_name
        self.config["display"] = {
            "prefix": "",
            "suffix": "",
            "decimal_places": 0,
            "color_coding": False,
            "thresholds": []
        }
        self.data["value"] = None
        self.data["previous_value"] = None
        self.data["change"] = None
        self.data["change_percentage"] = None
    
    def set_value(self, value: Union[int, float, str], previous_value: Union[int, float, str] = None) -> None:
        """Set the metric value.
        
        Args:
            value: Current value of the metric
            previous_value: Previous value for comparison
        """
        self.data["previous_value"] = self.data["value"] if previous_value is None else previous_value
        self.data["value"] = value
        
        # Calculate change if both values are numeric
        if (isinstance(value, (int, float)) and 
            isinstance(self.data["previous_value"], (int, float))):
            self.data["change"] = value - self.data["previous_value"]
            if self.data["previous_value"] != 0:
                self.data["change_percentage"] = (self.data["change"] / self.data["previous_value"]) * 100
            else:
                self.data["change_percentage"] = None
        else:
            self.data["change"] = None
            self.data["change_percentage"] = None
        
        self.last_data_refresh = datetime.now()
    
    def set_display_options(self, options: Dict[str, Any]) -> None:
        """Set display options for the metric.
        
        Args:
            options: Display options
        """
        self.config["display"].update(options)
        self.last_updated = datetime.now()
    
    def add_threshold(self, value: Union[int, float], color: str) -> None:
        """Add a color threshold for the metric.
        
        Args:
            value: Threshold value
            color: Color to use when value crosses threshold
        """
        self.config["display"]["thresholds"].append({"value": value, "color": color})
        self.config["display"]["color_coding"] = True
        self.last_updated = datetime.now()


class Dashboard:
    """A dashboard containing multiple widgets."""
    
    def __init__(self, 
                 name: str,
                 description: str = "",
                 layout: Dict[str, Any] = None):
        """Initialize a dashboard.
        
        Args:
            name: Dashboard name
            description: Dashboard description
            layout: Layout configuration
        """
        self.id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.layout = layout or {"columns": 12, "row_height": 100}
        self.widgets = {}  # Map of widget ID to widget
        self.created_at = datetime.now()
        self.last_updated = self.created_at
        self.last_accessed = self.created_at
    
    def add_widget(self, widget: DashboardWidget) -> None:
        """Add a widget to the dashboard.
        
        Args:
            widget: Widget to add
        """
        self.widgets[widget.id] = widget
        self.last_updated = datetime.now()
    
    def remove_widget(self, widget_id: str) -> bool:
        """Remove a widget from the dashboard.
        
        Args:
            widget_id: ID of the widget to remove
            
        Returns:
            True if removed, False if not found
        """
        if widget_id in self.widgets:
            del self.widgets[widget_id]
            self.last_updated = datetime.now()
            return True
        return False
    
    def get_widget(self, widget_id: str) -> Optional[DashboardWidget]:
        """Get a widget by ID.
        
        Args:
            widget_id: ID of the widget
            
        Returns:
            Widget if found, None otherwise
        """
        return self.widgets.get(widget_id)
    
    def get_widgets_by_type(self, widget_type: str) -> List[DashboardWidget]:
        """Get all widgets of a specific type.
        
        Args:
            widget_type: Type of widgets to get
            
        Returns:
            List of widgets of the specified type
        """
        return [w for w in self.widgets.values() if w.widget_type == widget_type]
    
    def update_layout(self, layout: Dict[str, Any]) -> None:
        """Update the dashboard layout.
        
        Args:
            layout: New layout configuration
        """
        self.layout.update(layout)
        self.last_updated = datetime.now()
    
    def record_access(self) -> None:
        """Record that the dashboard was accessed."""
        self.last_accessed = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the dashboard to a dictionary.
        
        Returns:
            Dictionary representation of the dashboard
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "layout": self.layout,
            "widget_ids": list(self.widgets.keys()),
            "created_at": self.created_at.isoformat(),
            "last_updated": self.last_updated.isoformat(),
            "last_accessed": self.last_accessed.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any], widgets: Dict[str, DashboardWidget] = None) -> 'Dashboard':
        """Create a Dashboard from a dictionary.
        
        Args:
            data: Dictionary representation of the dashboard
            widgets: Dictionary mapping widget IDs to DashboardWidget objects
            
        Returns:
            Dashboard object
        """
        dashboard = cls(
            name=data["name"],
            description=data["description"],
            layout=data["layout"]
        )
        
        dashboard.id = data["id"]
        dashboard.created_at = datetime.fromisoformat(data["created_at"])
        dashboard.last_updated = datetime.fromisoformat(data["last_updated"])
        dashboard.last_accessed = datetime.fromisoformat(data["last_accessed"])
        
        # Add widgets if provided
        if widgets:
            for widget_id in data["widget_ids"]:
                if widget_id in widgets:
                    dashboard.add_widget(widgets[widget_id])
        
        return dashboard