"""Configuration system for Passenger Interface components.

This module provides a unified configuration system for all passenger interface
components, ensuring consistent settings and easy management.
"""

from typing import Dict, Any, Optional
import json
import os
import logging
from pathlib import Path

from .exceptions import ConfigurationError


class PassengerInterfaceConfig:
    """Configuration manager for passenger interface components."""
    
    DEFAULT_CONFIG = {
        "display": {
            "refresh_interval": 30,  # seconds
            "emergency_refresh_interval": 5,  # seconds
            "default_orientation": "landscape",
            "default_resolution": [1920, 1080],
        },
        "mobile_app": {
            "session_timeout": 3600,  # seconds
            "max_sessions_per_user": 3,
            "default_features_enabled": True,
        },
        "kiosk": {
            "session_timeout": 300,  # seconds
            "idle_timeout": 60,  # seconds
            "default_functions_enabled": True,
        },
        "notification": {
            "default_channels": ["MOBILE_PUSH", "EMAIL"],
            "throttle_limit": 5,  # notifications per minute
            "promotional_opt_in": False,
        },
        "logging": {
            "level": "INFO",
            "file_path": "logs/passenger_interface.log",
            "rotation": "daily",
        },
    }
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize the configuration manager.
        
        Args:
            config_path: Path to the configuration file (JSON)
        """
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self.config_path = config_path
        self.config = self.DEFAULT_CONFIG.copy()
        
        if config_path:
            self._load_config(config_path)
        
        self.logger.info("Passenger Interface Configuration initialized")
    
    def _load_config(self, config_path: str) -> None:
        """Load configuration from a file.
        
        Args:
            config_path: Path to the configuration file (JSON)
            
        Raises:
            ConfigurationError: If the configuration file cannot be loaded
        """
        try:
            path = Path(config_path)
            if not path.exists():
                self.logger.warning(f"Configuration file {config_path} not found, using defaults")
                return
            
            with open(path, 'r') as f:
                file_config = json.load(f)
            
            # Update the default config with values from the file
            self._update_config_recursive(self.config, file_config)
            self.logger.info(f"Loaded configuration from {config_path}")
            
        except json.JSONDecodeError as e:
            error_msg = f"Invalid JSON in configuration file {config_path}: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg)
        except Exception as e:
            error_msg = f"Error loading configuration from {config_path}: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg)
    
    def _update_config_recursive(self, target: Dict[str, Any], source: Dict[str, Any]) -> None:
        """Recursively update configuration dictionary.
        
        Args:
            target: Target dictionary to update
            source: Source dictionary with new values
        """
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                self._update_config_recursive(target[key], value)
            else:
                target[key] = value
    
    def get(self, section: Optional[str] = None) -> Dict[str, Any]:
        """Get configuration values.
        
        Args:
            section: Optional section name to retrieve specific configuration
            
        Returns:
            Dict[str, Any]: Configuration values
            
        Raises:
            ConfigurationError: If the requested section does not exist
        """
        if section is None:
            return self.config
        
        if section not in self.config:
            error_msg = f"Configuration section '{section}' not found"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg)
        
        return self.config[section]
    
    def set(self, section: str, key: str, value: Any) -> None:
        """Set a configuration value.
        
        Args:
            section: Section name
            key: Configuration key
            value: Configuration value
            
        Raises:
            ConfigurationError: If the section does not exist
        """
        if section not in self.config:
            error_msg = f"Configuration section '{section}' not found"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg)
        
        self.config[section][key] = value
        self.logger.debug(f"Set configuration {section}.{key} = {value}")
    
    def save(self, config_path: Optional[str] = None) -> None:
        """Save the current configuration to a file.
        
        Args:
            config_path: Path to save the configuration file (JSON)
            
        Raises:
            ConfigurationError: If the configuration cannot be saved
        """
        path = config_path or self.config_path
        if not path:
            error_msg = "No configuration path specified"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg)
        
        try:
            # Ensure directory exists
            os.makedirs(os.path.dirname(path), exist_ok=True)
            
            with open(path, 'w') as f:
                json.dump(self.config, f, indent=2)
            
            self.logger.info(f"Saved configuration to {path}")
            
        except Exception as e:
            error_msg = f"Error saving configuration to {path}: {str(e)}"
            self.logger.error(error_msg)
            raise ConfigurationError(error_msg)