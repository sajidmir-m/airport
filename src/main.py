#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Smart Airport Management System - Main Application

This is the main entry point for the Smart Airport Management System.
It integrates all modules and provides a unified interface for airport operations.
"""

import os
import sys

# Add the parent directory to the Python path so modules can be found
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))) 

import logging
import argparse
from datetime import datetime, timedelta
import json
import uuid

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

# Import modules
try:
    # Security checkpoint module
    from src.security_checkpoint.security_checkpoint_manager import SecurityCheckpointManager
    from src.security_checkpoint.queue_management import QueueManager
    from src.security_checkpoint.security_analytics import SecurityAnalytics
    from src.security_checkpoint.visualization import CheckpointVisualization
    from src.security_checkpoint.simulation import CheckpointSimulation
    from src.security_checkpoint.dashboard_integration import SecurityDashboardIntegration
    from src.security_checkpoint.resource_integration import SecurityResourceIntegration
    
    # Resource allocation module
    from src.resource_allocation.resource_manager import ResourceAllocationManager
    from src.resource_allocation.allocation_algorithm import ResourceScheduler
    from src.resource_allocation.resource_group import TerminalResourceGroup
    
    # Dashboard module
    from src.dashboard.dashboard_manager import DashboardManager, AirportOperationsDashboard
    from src.dashboard.data_sources import DashboardDataProvider
    from src.dashboard.web_server import DashboardWebServer
    
    logger.info("Successfully imported all modules")
    
except ImportError as e:
    logger.error(f"Failed to import modules: {e}")
    sys.exit(1)


class SmartAirportSystem:
    """Main class for the Smart Airport Management System."""
    
    def __init__(self, config_path=None):
        """Initialize the Smart Airport System.
        
        Args:
            config_path: Path to configuration file
        """
        self.config = self._load_config(config_path)
        self.initialized = False
        
        # Initialize core components
        self.security_manager = None
        self.resource_manager = None
        self.dashboard_manager = None
        
        # Initialize integration components
        self.security_resource_integration = None
        self.security_dashboard_integration = None
        
        logger.info("Smart Airport System initialized")
    
    def _load_config(self, config_path):
        """Load configuration from file.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            Configuration dictionary
        """
        default_config = {
            "airport_code": "DEMO",
            "airport_name": "Demo International Airport",
            "data_directory": "data",
            "simulation_mode": True,
            "modules": {
                "security_checkpoint": True,
                "resource_allocation": True,
                "dashboard": True
            },
            "dashboard": {
                "port": 8080,
                "refresh_interval": 30
            }
        }
        
        if not config_path or not os.path.exists(config_path):
            logger.warning("Configuration file not found, using default configuration")
            return default_config
        
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                # Merge with default config to ensure all required fields exist
                for key, value in default_config.items():
                    if key not in config:
                        config[key] = value
                    elif isinstance(value, dict) and key in config:
                        for sub_key, sub_value in value.items():
                            if sub_key not in config[key]:
                                config[key][sub_key] = sub_value
                                
                logger.info(f"Loaded configuration from {config_path}")
                return config
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
            return default_config
    
    def initialize(self):
        """Initialize all system components."""
        if self.initialized:
            logger.warning("System already initialized")
            return
        
        # Create data directory if it doesn't exist
        data_dir = self.config.get("data_directory", "data")
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize security checkpoint module
        if self.config["modules"]["security_checkpoint"]:
            self._initialize_security_module(data_dir)
        
        # Initialize resource allocation module
        if self.config["modules"]["resource_allocation"]:
            self._initialize_resource_module(data_dir)
        
        # Initialize dashboard module
        if self.config["modules"]["dashboard"]:
            self._initialize_dashboard_module(data_dir)
        
        # Initialize integrations
        self._initialize_integrations()
        
        self.initialized = True
        logger.info("All system components initialized successfully")
    
    def _initialize_security_module(self, data_dir):
        """Initialize security checkpoint module.
        
        Args:
            data_dir: Data directory path
        """
        try:
            # Initialize security checkpoint manager
            security_data_path = os.path.join(data_dir, "security_checkpoint")
            os.makedirs(security_data_path, exist_ok=True)
            
            self.security_manager = SecurityCheckpointManager()
            
            # Load data if available
            checkpoint_data_file = os.path.join(security_data_path, "checkpoints.json")
            if os.path.exists(checkpoint_data_file):
                self.security_manager.load_from_file(checkpoint_data_file)
            
            # Initialize queue management
            self.queue_manager = QueueManager(self.security_manager)
            
            # Initialize security analytics
            self.security_analytics = SecurityAnalytics(self.security_manager, self.queue_manager)
            
            # Initialize visualization if not in headless mode
            if not self.config.get("headless_mode", False):
                self.checkpoint_visualization = CheckpointVisualization(
                    self.security_manager, self.queue_manager, self.security_analytics
                )
            
            # Initialize simulation if in simulation mode
            if self.config.get("simulation_mode", False):
                self.checkpoint_simulation = CheckpointSimulation(
                    self.security_manager, self.queue_manager
                )
            
            logger.info("Security checkpoint module initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize security module: {e}")
            raise
    
    def _initialize_resource_module(self, data_dir):
        """Initialize resource allocation module.
        
        Args:
            data_dir: Data directory path
        """
        try:
            # Initialize resource allocation manager
            resource_data_path = os.path.join(data_dir, "resource_allocation")
            os.makedirs(resource_data_path, exist_ok=True)
            
            self.resource_manager = ResourceAllocationManager()
            
            # Load data if available
            resource_data_file = os.path.join(resource_data_path, "resources.json")
            if os.path.exists(resource_data_file):
                self.resource_manager.load_from_file(resource_data_file)
            
            # Initialize resource scheduler
            self.resource_scheduler = ResourceScheduler(self.resource_manager)
            
            # Initialize terminal resource groups
            self.terminal_groups = {}
            airport_config = self.config.get("airport", {})
            terminals = airport_config.get("terminals", ["A", "B", "C"])
            
            for terminal in terminals:
                self.terminal_groups[terminal] = TerminalResourceGroup(
                    f"Terminal {terminal}", terminal
                )
            
            logger.info("Resource allocation module initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize resource module: {e}")
            raise
    
    def _initialize_dashboard_module(self, data_dir):
        """Initialize dashboard module.
        
        Args:
            data_dir: Data directory path
        """
        try:
            # Initialize dashboard manager
            dashboard_data_path = os.path.join(data_dir, "dashboard")
            os.makedirs(dashboard_data_path, exist_ok=True)
            
            # Initialize data sources
            self.dashboard_data_sources = DashboardDataProvider()
            
            # Register system components as data sources
            if hasattr(self, 'security_manager'):
                self.dashboard_data_sources.register_security_system(self.security_manager)
            
            if hasattr(self, 'queue_manager'):
                self.dashboard_data_sources.register_queue_system(self.queue_manager)
            
            if hasattr(self, 'security_analytics'):
                self.dashboard_data_sources.register_security_analytics(self.security_analytics)
            
            if hasattr(self, 'resource_manager'):
                self.dashboard_data_sources.register_resource_system(self.resource_manager)
            
            # Initialize dashboard manager
            self.dashboard_manager = DashboardManager(dashboard_data_path)
            
            # Set data source mapping expected by DashboardManager
            self.dashboard_manager.data_sources = {
                'passenger_flow': self.dashboard_data_sources,
                'queue_length': self.dashboard_data_sources,
                'baggage_tracking': self.dashboard_data_sources,
                'flight_status': self.dashboard_data_sources,
                'security_status': self.dashboard_data_sources,
                'resource_utilization': self.dashboard_data_sources,
                'staff_availability': self.dashboard_data_sources,
                'airport_info': self.dashboard_data_sources
            }
            
            # Create airport operations dashboard
            self.airport_dashboard = AirportOperationsDashboard(self.dashboard_manager)
            # Register data sources used by AirportOperationsDashboard widgets
            try:
                self.airport_dashboard.register_data_sources()
                self.airport_dashboard.create_default_dashboard()
            except Exception as dash_err:
                logger.warning(f"Failed to create default airport operations dashboard: {dash_err}")
            
            # Load dashboard configuration if available
            dashboard_config_file = os.path.join(dashboard_data_path, "dashboard_config.json")
            if os.path.exists(dashboard_config_file):
                self.dashboard_manager.load_from_file(dashboard_config_file)
            
            logger.info("Dashboard module initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize dashboard module: {e}")
            raise
    
    def _initialize_integrations(self):
        """Initialize integrations between modules."""
        try:
            # Initialize security-resource integration if both modules are available
            if hasattr(self, 'security_manager') and hasattr(self, 'resource_manager'):
                self.security_resource_integration = SecurityResourceIntegration(
                    self.security_manager, self.resource_manager
                )
                
                # Initialize the integration
                integration_result = self.security_resource_integration.initialize_integration()
                logger.info(f"Security-Resource integration initialized: {integration_result}")
            
            # Initialize security-dashboard integration if both modules are available
            if hasattr(self, 'security_manager') and hasattr(self, 'dashboard_manager'):
                self.security_dashboard_integration = SecurityDashboardIntegration(
                    self.security_manager,
                    self.queue_manager if hasattr(self, 'queue_manager') else None,
                    self.security_analytics if hasattr(self, 'security_analytics') else None
                )
                
                # Register with dashboard data sources
                if hasattr(self, 'dashboard_data_sources'):
                    self.dashboard_data_sources.register_security_dashboard_integration(
                        self.security_dashboard_integration
                    )
                
                logger.info("Security-Dashboard integration initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize integrations: {e}")
            raise
    
    def start(self):
        """Start the Smart Airport System."""
        if not self.initialized:
            logger.warning("System not initialized, initializing now")
            self.initialize()
        
        logger.info("Starting Smart Airport System")
        
        # Start simulation if in simulation mode
        if self.config.get("simulation_mode", False) and hasattr(self, 'checkpoint_simulation'):
            simulation_config = self.config.get("simulation", {})
            duration = simulation_config.get("duration", 60)  # minutes
            passenger_rate = simulation_config.get("passenger_rate", 10)  # passengers per minute
            
            logger.info(f"Starting simulation for {duration} minutes with {passenger_rate} passengers/minute")
            self.checkpoint_simulation.start_simulation(duration, passenger_rate)
        
        # Start dashboard server if dashboard module is enabled
        if self.config["modules"]["dashboard"] and hasattr(self, 'dashboard_manager'):
            dashboard_config = self.config.get("dashboard", {})
            port = dashboard_config.get("port", 8080)
            
            logger.info(f"Starting dashboard server on port {port}")
            server = DashboardWebServer(self.dashboard_manager, self.dashboard_data_sources, port=port)
            try:
                logger.info(f"Dashboard available at http://localhost:{port}/")
                server.start()
            except KeyboardInterrupt:
                logger.info("Received keyboard interrupt, stopping server")
                server.stop()
        
        logger.info("Smart Airport System started successfully")
        
        # In a real implementation, this would keep the system running
        # For this example, we'll just return
        return True
    
    def stop(self):
        """Stop the Smart Airport System."""
        logger.info("Stopping Smart Airport System")
        
        # Stop simulation if running
        if hasattr(self, 'checkpoint_simulation'):
            logger.info("Stopping simulation")
            self.checkpoint_simulation.stop_simulation()
        
        # Save data before stopping
        self._save_data()
        
        logger.info("Smart Airport System stopped successfully")
        return True
    
    def _save_data(self):
        """Save all data to files."""
        data_dir = self.config.get("data_directory", "data")
        
        # Save security checkpoint data
        if hasattr(self, 'security_manager'):
            security_data_path = os.path.join(data_dir, "security_checkpoint")
            os.makedirs(security_data_path, exist_ok=True)
            
            checkpoint_data_file = os.path.join(security_data_path, "checkpoints.json")
            self.security_manager.save_to_file(checkpoint_data_file)
            logger.info(f"Saved security checkpoint data to {checkpoint_data_file}")
        
        # Save resource allocation data
        if hasattr(self, 'resource_manager'):
            resource_data_path = os.path.join(data_dir, "resource_allocation")
            os.makedirs(resource_data_path, exist_ok=True)
            
            resource_data_file = os.path.join(resource_data_path, "resources.json")
            self.resource_manager.save_to_file(resource_data_file)
            logger.info(f"Saved resource allocation data to {resource_data_file}")
        
        # Save dashboard configuration
        if hasattr(self, 'dashboard_manager'):
            dashboard_data_path = os.path.join(data_dir, "dashboard")
            os.makedirs(dashboard_data_path, exist_ok=True)
            
            dashboard_config_file = os.path.join(dashboard_data_path, "dashboard_config.json")
            self.dashboard_manager.save_to_file(dashboard_config_file)
            logger.info(f"Saved dashboard configuration to {dashboard_config_file}")


def main():
    """Main entry point for the application."""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Smart Airport Management System")
    parser.add_argument(
        "-c", "--config", 
        help="Path to configuration file",
        default="config.json"
    )
    parser.add_argument(
        "-s", "--simulation",
        help="Run in simulation mode",
        action="store_true"
    )
    parser.add_argument(
        "-d", "--dashboard",
        help="Start dashboard server",
        action="store_true"
    )
    parser.add_argument(
        "-p", "--port",
        help="Dashboard server port",
        type=int,
        default=8080
    )
    
    args = parser.parse_args()
    
    # Override config with command line arguments
    config_path = args.config
    
    # Create and start the system
    try:
        system = SmartAirportSystem(config_path)
        
        # Override config with command line arguments
        if args.simulation:
            system.config["simulation_mode"] = True
        
        if args.dashboard:
            system.config["modules"]["dashboard"] = True
            system.config["dashboard"]["port"] = args.port
        
        # Initialize and start the system
        system.initialize()
        system.start()
        
        # In a real implementation, this would keep the system running
        # For this example, we'll just exit
        logger.info("System running. Press Ctrl+C to exit.")
        
        # Simulate running for a while
        try:
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt, stopping system")
            system.stop()
        
    except Exception as e:
        logger.error(f"Error running Smart Airport System: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()