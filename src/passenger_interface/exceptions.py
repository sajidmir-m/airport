"""Custom exceptions for the Passenger Interface module.

This module defines custom exceptions used throughout the passenger interface components
to provide consistent error handling and reporting.
"""


class PassengerInterfaceError(Exception):
    """Base exception for all passenger interface errors."""
    pass


class ValidationError(PassengerInterfaceError):
    """Exception raised for validation errors in input data."""
    
    def __init__(self, message: str, field: str = None):
        self.field = field
        self.message = message
        super().__init__(f"{message} (field: {field})" if field else message)


class AuthenticationError(PassengerInterfaceError):
    """Exception raised for authentication failures."""
    pass


class SessionError(PassengerInterfaceError):
    """Exception raised for session-related errors."""
    pass


class ResourceNotFoundError(PassengerInterfaceError):
    """Exception raised when a requested resource is not found."""
    
    def __init__(self, resource_type: str, resource_id: str):
        self.resource_type = resource_type
        self.resource_id = resource_id
        message = f"{resource_type} with ID '{resource_id}' not found"
        super().__init__(message)


class DisplayError(PassengerInterfaceError):
    """Exception raised for errors in the display system."""
    pass


class KioskError(PassengerInterfaceError):
    """Exception raised for errors in the kiosk system."""
    pass


class MobileAppError(PassengerInterfaceError):
    """Exception raised for errors in the mobile app system."""
    pass


class NotificationError(PassengerInterfaceError):
    """Exception raised for errors in the notification system."""
    pass


class ConfigurationError(PassengerInterfaceError):
    """Exception raised for configuration errors."""
    pass


class IntegrationError(PassengerInterfaceError):
    """Exception raised for errors in integration between components."""
    pass


class ExternalServiceError(PassengerInterfaceError):
    """Exception raised for errors in external service calls."""
    
    def __init__(self, service_name: str, message: str, original_error: Exception = None):
        self.service_name = service_name
        self.original_error = original_error
        formatted_message = f"Error in external service '{service_name}': {message}"
        super().__init__(formatted_message)