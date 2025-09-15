from typing import Dict, Any, Optional, List
from flask import Flask, jsonify, request, send_from_directory, render_template, abort
from flask_cors import CORS
import os
import logging
import json
from datetime import datetime
import threading
import time

# Import dashboard components
from src.dashboard.dashboard_manager import DashboardManager
from src.dashboard.dashboard_model import Dashboard, DashboardWidget
from src.dashboard.data_sources import DashboardDataProvider

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DashboardWebServer:
    """Web server for the dashboard interface."""
    
    def __init__(self, dashboard_manager: DashboardManager, data_provider: DashboardDataProvider, 
                 static_folder: str = None, port: int = 5000):
        """Initialize the dashboard web server.
        
        Args:
            dashboard_manager: Dashboard manager instance
            data_provider: Dashboard data provider instance
            static_folder: Folder containing static files (HTML, CSS, JS)
            port: Port to run the server on
        """
        self.dashboard_manager = dashboard_manager
        self.data_provider = data_provider
        self.port = port
        
        # Create Flask app
        self.app = Flask(__name__, 
                         static_folder=static_folder or os.path.join(os.path.dirname(__file__), 'static'),
                         static_url_path='/static')
        
        # Enable CORS
        CORS(self.app)
        
        # Register routes
        self._register_routes()
        
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def _register_routes(self):
        """Register API routes."""
        # API routes
        self.app.route('/api/dashboards')(self.get_dashboards)
        self.app.route('/api/dashboards/<dashboard_id>')(self.get_dashboard)
        self.app.route('/api/dashboards/<dashboard_id>/data')(self.get_dashboard_data)
        self.app.route('/api/widgets/<widget_id>')(self.get_widget)
        self.app.route('/api/widgets/<widget_id>/data')(self.get_widget_data)
        self.app.route('/api/settings')(self.get_settings)
        self.app.route('/api/settings', methods=['PUT'])(self.update_settings)
        self.app.route('/api/data_sources')(self.get_data_sources)
        self.app.route('/api/data_sources/<data_source>')(self.get_data_source_data)
        
        # CRUD operations for dashboards
        self.app.route('/api/dashboards', methods=['POST'])(self.create_dashboard)
        self.app.route('/api/dashboards/<dashboard_id>', methods=['PUT'])(self.update_dashboard)
        self.app.route('/api/dashboards/<dashboard_id>', methods=['DELETE'])(self.delete_dashboard)
        
        # CRUD operations for widgets
        self.app.route('/api/dashboards/<dashboard_id>/widgets', methods=['POST'])(self.create_widget)
        self.app.route('/api/widgets/<widget_id>', methods=['PUT'])(self.update_widget)
        self.app.route('/api/widgets/<widget_id>', methods=['DELETE'])(self.delete_widget)
        
        # Real-time data streaming endpoint
        self.app.route('/api/stream/<dashboard_id>')(self.stream_dashboard_data)
        
        # Frontend routes
        self.app.route('/')(self.index)
        self.app.route('/dashboard/<dashboard_id>')(self.dashboard_view)
        self.app.route('/settings')(self.settings_view)
    
    def start(self):
        """Start the web server."""
        self.logger.info(f"Starting dashboard web server on port {self.port}")
        # Start background data refresh thread
        self.running = True
        self.refresh_thread = threading.Thread(target=self._background_refresh)
        self.refresh_thread.daemon = True
        self.refresh_thread.start()
        
        self.app.run(host='127.0.0.1', port=self.port, debug=False, threaded=True)
    
    def stop(self):
        """Stop the web server."""
        self.logger.info("Stopping dashboard web server")
        self.running = False
        if hasattr(self, 'refresh_thread') and self.refresh_thread.is_alive():
            self.refresh_thread.join(timeout=5)
        # In a production environment, you would need to properly shut down the Flask server
        # For development, this is typically handled by Ctrl+C
        
    def _background_refresh(self):
        """Background thread to refresh dashboard data."""
        while self.running:
            try:
                # Refresh all active dashboards
                for dashboard_id in self.dashboard_manager.dashboards:
                    self.dashboard_manager.refresh_dashboard_data(dashboard_id)
                    
                # Sleep for a while before next refresh
                time.sleep(30)  # Refresh every 30 seconds
            except Exception as e:
                self.logger.error(f"Error in background refresh: {e}")
                time.sleep(60)  # Wait longer if there was an error
    
    # API Endpoints
    def get_dashboards(self):
        """Get all dashboards."""
        dashboards = []
        for dashboard_id, dashboard in self.dashboard_manager.dashboards.items():
                    dashboards.append({
            "id": dashboard.id,
            "name": dashboard.name,
            "description": dashboard.description,
            "last_updated": dashboard.last_updated.isoformat(),
            "widget_count": len(dashboard.widgets),
            "widgets": [{
                "id": widget_id,
                "type": widget.widget_type,
                "title": widget.title,
                "position": widget.position,
                "size": widget.size,
                "refresh_interval": widget.refresh_interval,
                "data_source": widget.data_source
            } for widget_id, widget in dashboard.widgets.items()]
        })
        
        return jsonify(dashboards)
    
    def get_dashboard(self, dashboard_id):
        """Get a specific dashboard."""
        dashboard = self.dashboard_manager.get_dashboard(dashboard_id)
        
        if not dashboard:
            return jsonify({"error": f"Dashboard {dashboard_id} not found"}), 404
        
        return jsonify({
            "id": dashboard.id,
            "name": dashboard.name,
            "description": dashboard.description,
            "layout": dashboard.layout,
            "widgets": [{
                "id": widget_id,
                "type": widget.widget_type,
                "title": widget.title,
                "position": widget.position,
                "size": widget.size,
                "refresh_interval": widget.refresh_interval,
                "data_source": getattr(widget, 'data_source', None),
                "chart_type": widget.config.get("chart_type") if hasattr(widget, 'config') else None,
                "columns": widget.config.get("columns") if hasattr(widget, 'config') else None,
                "metric_name": widget.config.get("metric_name") if hasattr(widget, 'config') else None
            } for widget_id, widget in dashboard.widgets.items()],
            "created_at": dashboard.created_at.isoformat(),
            "last_updated": dashboard.last_updated.isoformat(),
            "last_accessed": dashboard.last_accessed.isoformat()
        })
    
    def get_dashboard_data(self, dashboard_id):
        """Get data for a specific dashboard."""
        dashboard = self.dashboard_manager.get_dashboard(dashboard_id)
        
        if not dashboard:
            return jsonify({"error": f"Dashboard {dashboard_id} not found"}), 404
        
        # Refresh dashboard data
        self.dashboard_manager.refresh_dashboard_data(dashboard_id)
        
        # Collect widget data
        widgets_data = []
        for widget_id, widget in dashboard.widgets.items():
            widgets_data.append({
                "id": widget_id,
                "type": widget.widget_type,
                "title": widget.title,
                "data": widget.data,
                "config": widget.config,
                "position": widget.position,
                "size": widget.size
            })
        
        return jsonify({
            "id": dashboard.id,
            "name": dashboard.name,
            "widgets": widgets_data,
            "timestamp": datetime.now().isoformat()
        })
    
    def get_widget(self, widget_id):
        """Get a specific widget."""
        widget = self.dashboard_manager.widgets.get(widget_id)
        
        if not widget:
            return jsonify({"error": f"Widget {widget_id} not found"}), 404
        
        return jsonify({
            "id": widget.id,
            "type": widget.widget_type,
            "title": widget.title,
            "position": widget.position,
            "size": widget.size,
            "refresh_interval": widget.refresh_interval,
            "data_source": widget.data_source,
            "config": widget.config,
            "last_updated": widget.last_updated.isoformat()
        })
    
    def get_widget_data(self, widget_id):
        """Get data for a specific widget."""
        widget = self.dashboard_manager.widgets.get(widget_id)
        
        if not widget:
            return jsonify({"error": f"Widget {widget_id} not found"}), 404
        
        # Refresh widget data
        self.dashboard_manager.refresh_widget_data(widget_id)
        
        return jsonify({
            "id": widget.id,
            "data": widget.data,
            "timestamp": datetime.now().isoformat()
        })
    
    # CRUD operations for dashboards
    def create_dashboard(self):
        """Create a new dashboard."""
        data = request.json
        if not data or 'name' not in data:
            return jsonify({"error": "Dashboard name is required"}), 400
            
        try:
            dashboard = self.dashboard_manager.create_dashboard(
                name=data['name'],
                description=data.get('description', ''),
                layout=data.get('layout', {})
            )
            
            return jsonify({
                "id": dashboard.id,
                "name": dashboard.name,
                "description": dashboard.description,
                "created_at": dashboard.created_at.isoformat()
            }), 201
        except Exception as e:
            self.logger.error(f"Error creating dashboard: {e}")
            return jsonify({"error": str(e)}), 500
    
    def update_dashboard(self, dashboard_id):
        """Update an existing dashboard."""
        dashboard = self.dashboard_manager.get_dashboard(dashboard_id)
        
        if not dashboard:
            return jsonify({"error": f"Dashboard {dashboard_id} not found"}), 404
            
        data = request.json
        if not data:
            return jsonify({"error": "No update data provided"}), 400
            
        try:
            # Update dashboard properties
            if 'name' in data:
                dashboard.name = data['name']
            if 'description' in data:
                dashboard.description = data['description']
            if 'layout' in data:
                dashboard.layout = data['layout']
                
            dashboard.last_updated = datetime.now()
            
            return jsonify({
                "id": dashboard.id,
                "name": dashboard.name,
                "description": dashboard.description,
                "last_updated": dashboard.last_updated.isoformat()
            })
        except Exception as e:
            self.logger.error(f"Error updating dashboard: {e}")
            return jsonify({"error": str(e)}), 500
    
    def delete_dashboard(self, dashboard_id):
        """Delete a dashboard."""
        result = self.dashboard_manager.delete_dashboard(dashboard_id)
        
        if result:
            return jsonify({"success": True, "message": f"Dashboard {dashboard_id} deleted"})
        else:
            return jsonify({"error": f"Dashboard {dashboard_id} not found"}), 404
    
    # CRUD operations for widgets
    def create_widget(self, dashboard_id):
        """Create a new widget in a dashboard."""
        dashboard = self.dashboard_manager.get_dashboard(dashboard_id)
        
        if not dashboard:
            return jsonify({"error": f"Dashboard {dashboard_id} not found"}), 404
            
        data = request.json
        if not data or 'type' not in data or 'title' not in data:
            return jsonify({"error": "Widget type and title are required"}), 400
            
        try:
            widget_type = data['type']
            widget = None
            
            # Create widget based on type
            if widget_type == 'chart':
                widget = self.dashboard_manager.create_chart_widget(
                    title=data['title'],
                    chart_type=data.get('chart_type', 'line'),
                    position=data.get('position'),
                    size=data.get('size'),
                    refresh_interval=data.get('refresh_interval', 60),
                    data_source=data.get('data_source')
                )
            elif widget_type == 'table':
                widget = self.dashboard_manager.create_table_widget(
                    title=data['title'],
                    columns=data.get('columns', []),
                    position=data.get('position'),
                    size=data.get('size'),
                    refresh_interval=data.get('refresh_interval', 60),
                    data_source=data.get('data_source')
                )
            elif widget_type == 'metric':
                widget = self.dashboard_manager.create_metric_widget(
                    title=data['title'],
                    metric_name=data.get('metric_name', data['title']),
                    position=data.get('position'),
                    size=data.get('size'),
                    refresh_interval=data.get('refresh_interval', 60),
                    data_source=data.get('data_source')
                )
            else:
                return jsonify({"error": f"Unsupported widget type: {widget_type}"}), 400
                
            # Add widget to dashboard
            self.dashboard_manager.add_widget_to_dashboard(dashboard_id, widget.id)
            
            return jsonify({
                "id": widget.id,
                "type": widget.widget_type,
                "title": widget.title,
                "dashboard_id": dashboard_id
            }), 201
        except Exception as e:
            self.logger.error(f"Error creating widget: {e}")
            return jsonify({"error": str(e)}), 500
    
    def update_widget(self, widget_id):
        """Update an existing widget."""
        widget = self.dashboard_manager.widgets.get(widget_id)
        
        if not widget:
            return jsonify({"error": f"Widget {widget_id} not found"}), 404
            
        data = request.json
        if not data:
            return jsonify({"error": "No update data provided"}), 400
            
        try:
            # Update widget properties
            if 'title' in data:
                widget.title = data['title']
            if 'position' in data:
                widget.position = data['position']
            if 'size' in data:
                widget.size = data['size']
            if 'refresh_interval' in data:
                widget.refresh_interval = data['refresh_interval']
            if 'config' in data:
                widget.update_config(data['config'])
                
            return jsonify({
                "id": widget.id,
                "type": widget.widget_type,
                "title": widget.title,
                "last_updated": widget.last_updated.isoformat()
            })
        except Exception as e:
            self.logger.error(f"Error updating widget: {e}")
            return jsonify({"error": str(e)}), 500
    
    def delete_widget(self, widget_id):
        """Delete a widget."""
        result = self.dashboard_manager.delete_widget(widget_id)
        
        if result:
            return jsonify({"success": True, "message": f"Widget {widget_id} deleted"})
        else:
            return jsonify({"error": f"Widget {widget_id} not found"}), 404
    
    def stream_dashboard_data(self, dashboard_id):
        """Stream real-time data for a dashboard."""
        # This would typically use Server-Sent Events (SSE) or WebSockets
        # For now, we'll just return the current data
        return self.get_dashboard_data(dashboard_id)
    
    # Frontend routes
    def index(self):
        """Serve the main dashboard page."""
        return send_from_directory(self.app.static_folder, 'index.html')
    
    def dashboard_view(self, dashboard_id):
        """Serve a specific dashboard page."""
        # Check if dashboard exists
        dashboard = self.dashboard_manager.get_dashboard(dashboard_id)
        if not dashboard:
            abort(404)
        return send_from_directory(self.app.static_folder, 'index.html')
        
    def settings_view(self):
        """Serve the settings page."""
        return send_from_directory(self.app.static_folder, 'settings.html')
    
    # Settings API endpoints
    def get_settings(self):
        """Get system settings."""
        try:
            # Default settings
            settings = {
                "default_refresh_interval": 60,  # seconds
                "theme": "light",
                "data_retention_days": 30
            }
            
            # Try to load custom settings if they exist
            settings_file = os.path.join(os.path.dirname(__file__), 'settings.json')
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    custom_settings = json.load(f)
                    settings.update(custom_settings)
            
            return jsonify(settings)
        except Exception as e:
            self.logger.error(f"Error loading settings: {e}")
            return jsonify({"error": str(e)}), 500
    
    def update_settings(self):
        """Update system settings."""
        try:
            data = request.json
            if not data:
                return jsonify({"error": "No settings data provided"}), 400
            
            # Validate settings
            if 'default_refresh_interval' in data and not isinstance(data['default_refresh_interval'], int):
                return jsonify({"error": "default_refresh_interval must be an integer"}), 400
            
            if 'data_retention_days' in data and not isinstance(data['data_retention_days'], int):
                return jsonify({"error": "data_retention_days must be an integer"}), 400
            
            # Save settings
            settings_file = os.path.join(os.path.dirname(__file__), 'settings.json')
            
            # Load existing settings if they exist
            existing_settings = {}
            if os.path.exists(settings_file):
                with open(settings_file, 'r') as f:
                    existing_settings = json.load(f)
            
            # Update settings
            existing_settings.update(data)
            
            # Write settings back to file
            with open(settings_file, 'w') as f:
                json.dump(existing_settings, f, indent=2)
            
            return jsonify({"success": True, "message": "Settings updated successfully"})
        except Exception as e:
            self.logger.error(f"Error updating settings: {e}")
            return jsonify({"error": str(e)}), 500
    
    # Data sources API endpoint
    def get_data_sources(self):
        """Get available data sources."""
        try:
            # Get data sources from the data provider
            sources = self.data_provider.get_available_data_sources()
            
            # If no sources are available, return some default ones for demonstration
            if not sources:
                sources = [
                    {
                        "id": "security_checkpoint",
                        "name": "Security Checkpoint",
                        "description": "Data from security checkpoint systems",
                        "type": "real-time",
                        "status": "active",
                        "last_updated": datetime.now().isoformat(),
                        "metrics": {
                            "data_points": 1250,
                            "refresh_rate": "30s"
                        }
                    },
                    {
                        "id": "flight_data",
                        "name": "Flight Information",
                        "description": "Flight schedules and status updates",
                        "type": "real-time",
                        "status": "active",
                        "last_updated": datetime.now().isoformat(),
                        "metrics": {
                            "data_points": 845,
                            "refresh_rate": "60s"
                        }
                    },
                    {
                        "id": "baggage_tracking",
                        "name": "Baggage Tracking",
                        "description": "Baggage handling and tracking system",
                        "type": "real-time",
                        "status": "active",
                        "last_updated": datetime.now().isoformat(),
                        "metrics": {
                            "data_points": 2150,
                            "refresh_rate": "15s"
                        }
                    },
                    {
                        "id": "resource_utilization",
                        "name": "Resource Utilization",
                        "description": "Airport resource allocation and utilization",
                        "type": "real-time",
                        "status": "active",
                        "last_updated": datetime.now().isoformat(),
                        "metrics": {
                            "data_points": 520,
                            "refresh_rate": "60s"
                        }
                    },
                    {
                        "id": "queue_length",
                        "name": "Queue Length",
                        "description": "Queue length at various airport checkpoints",
                        "type": "real-time",
                        "status": "active",
                        "last_updated": datetime.now().isoformat(),
                        "metrics": {
                            "data_points": 320,
                            "refresh_rate": "30s"
                        }
                    }
                ]
            
            return jsonify(sources)
        except Exception as e:
            self.logger.error(f"Error getting data sources: {e}")
            return jsonify({"error": str(e)}), 500
    
    def get_data_source_data(self, data_source):
        """Get data from a specific data source."""
        try:
            data = self.data_provider.get_data(data_source)
            return jsonify(data)
        except Exception as e:
            self.logger.error(f"Error getting data from {data_source}: {e}")
            return jsonify({"error": str(e)}), 500