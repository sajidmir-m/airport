# Main entry point for the AI Smart Airport Dashboard

import os
import sys
import logging
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('smart_airport.log')
    ]
)

logger = logging.getLogger('smart_airport')

# Add the project root directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the web server and required components
try:
    from src.dashboard.web_server import DashboardWebServer
    from src.dashboard.dashboard_manager import DashboardManager
    from src.dashboard.data_sources import DashboardDataProvider
    logger.info("Successfully imported dashboard components")
except ImportError as e:
    logger.error(f"Failed to import dashboard components: {e}")
    sys.exit(1)

def create_airport_dashboards(dashboard_manager, data_provider):
    """Create pre-existing dashboards for all available airports."""
    
    # Define airports with their details
    airports = [
        {
            'code': 'DEL',
            'name': 'Indira Gandhi International Airport',
            'city': 'Delhi',
            'country': 'India',
            'description': 'Major international airport serving Delhi and NCR region'
        },
        {
            'code': 'BLR',
            'name': 'Kempegowda International Airport',
            'city': 'Bangalore',
            'country': 'India',
            'description': 'Modern international airport serving Bangalore and Karnataka'
        },
        {
            'code': 'GOX',
            'name': 'Goa International Airport',
            'city': 'Goa',
            'country': 'India',
            'description': 'Coastal airport serving Goa and nearby regions'
        },
        {
            'code': 'PNY',
            'name': 'Puducherry Airport',
            'city': 'Puducherry',
            'country': 'India',
            'description': 'Regional airport serving Puducherry and Tamil Nadu'
        },
        {
            'code': 'IXJ',
            'name': 'Jammu Airport',
            'city': 'Jammu',
            'country': 'India',
            'description': 'Regional airport serving Jammu and Kashmir'
        },
        {
            'code': 'SXR',
            'name': 'Srinagar Airport',
            'city': 'Srinagar',
            'country': 'India',
            'description': 'Regional airport serving Srinagar and Kashmir Valley'
        }
    ]
    
    for airport in airports:
        # Create dashboard for each airport
        dashboard = dashboard_manager.create_dashboard(
            name=f"{airport['code']} - {airport['name']}",
            description=airport['description'],
            layout={'type': 'grid', 'columns': 3, 'rows': 4}
        )
        
        # Add airport info widget
        info_widget = dashboard_manager.create_metric_widget(
            title=f"{airport['code']} Airport Info",
            metric_name='airport_info',
            position={'x': 0, 'y': 0},
            size={'width': 1, 'height': 1},
            data_source='airport_info'
        )
        dashboard.add_widget(info_widget)
        
        # Add passenger flow widget
        passenger_widget = dashboard_manager.create_chart_widget(
            title="Passenger Flow",
            chart_type="line",
            position={'x': 1, 'y': 0},
            size={'width': 2, 'height': 1},
            data_source='passenger_flow'
        )
        dashboard.add_widget(passenger_widget)
        
        # Add queue length widget
        queue_widget = dashboard_manager.create_chart_widget(
            title="Queue Lengths",
            chart_type="bar",
            position={'x': 0, 'y': 1},
            size={'width': 1, 'height': 1},
            data_source='queue_length'
        )
        dashboard.add_widget(queue_widget)
        
        # Add baggage tracking widget with conveyor belt visualization
        baggage_widget = dashboard_manager.create_chart_widget(
            title="Baggage Tracking",
            chart_type="custom",  # Custom type for conveyor belt visualization
            position={'x': 1, 'y': 1},
            size={'width': 2, 'height': 2},
            data_source='baggage_tracking'
        )
        dashboard.add_widget(baggage_widget)
        
        # Add flight status widget
        flight_widget = dashboard_manager.create_table_widget(
            title="Flight Status",
            columns=['Flight Number', 'Origin', 'Destination', 'Status', 'Departure Time', 'Gate'],
            position={'x': 0, 'y': 2},
            size={'width': 3, 'height': 1},
            data_source='flight_status'
        )
        dashboard.add_widget(flight_widget)
        
        # Add security checkpoint widget
        security_widget = dashboard_manager.create_metric_widget(
            title="Security Status",
            metric_name='security_status',
            position={'x': 0, 'y': 3},
            size={'width': 1, 'height': 1},
            data_source='security_status'
        )
        dashboard.add_widget(security_widget)
        
        # Add resource utilization widget
        resource_widget = dashboard_manager.create_chart_widget(
            title="Resource Utilization",
            chart_type="pie",
            position={'x': 1, 'y': 3},
            size={'width': 1, 'height': 1},
            data_source='resource_utilization'
        )
        dashboard.add_widget(resource_widget)
        
        # Add staff availability widget
        staff_widget = dashboard_manager.create_metric_widget(
            title="Staff Available",
            metric_name='staff_availability',
            position={'x': 2, 'y': 3},
            size={'width': 1, 'height': 1},
            data_source='staff_availability'
        )
        dashboard.add_widget(staff_widget)
        
        logger.info(f"Created dashboard for {airport['code']} airport")
    
    logger.info(f"Created {len(airports)} airport dashboards")

def main():
    try:
        # Create data directory if it doesn't exist
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(data_dir, exist_ok=True)
        
        # Load configuration if available
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        port = 5000
        if os.path.exists(config_path):
            try:
                with open(config_path, "r") as f:
                    config = json.load(f)
                    port = int(config.get("dashboard", {}).get("port", port))
            except Exception as cfg_err:
                logger.warning(f"Failed to load config.json, using defaults: {cfg_err}")

        # Create dashboard data directory
        dashboard_data_path = os.path.join(data_dir, "dashboard")
        os.makedirs(dashboard_data_path, exist_ok=True)
        
        # Create the dashboard manager and data provider
        dashboard_manager = DashboardManager(dashboard_data_path)
        data_provider = DashboardDataProvider()
        
        # Register data sources
        dashboard_manager.data_sources = {
            'passenger_flow': data_provider,
            'queue_length': data_provider,
            'baggage_tracking': data_provider,
            'flight_status': data_provider,
            'security_status': data_provider,
            'resource_utilization': data_provider,
            'staff_availability': data_provider,
            'airport_info': data_provider
        }
        
        # Create pre-existing dashboards for all airports
        create_airport_dashboards(dashboard_manager, data_provider)
        
        # Create and start the dashboard web server
        server = DashboardWebServer(dashboard_manager, data_provider, port=port)
        try:
            logger.info("Starting AI Smart Airport Dashboard...")
            logger.info(f"Access the dashboard at http://localhost:{port}")
            server.start()
        except KeyboardInterrupt:
            logger.info("\nShutting down the server...")
            server.stop()
            logger.info("Server stopped.")
    except Exception as e:
        logger.error(f"Error starting dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()