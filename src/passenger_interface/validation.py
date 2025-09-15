"""Data validation for Passenger Interface components.

This module provides validation functions for data used in passenger interface components.
"""

import re
from typing import Dict, Any, List, Optional, Union, Callable
import logging
from datetime import datetime

from .exceptions import ValidationError


class DataValidator:
    """Validator for passenger interface data."""
    
    def __init__(self):
        """Initialize the data validator."""
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
    
    def validate_required(self, data: Dict[str, Any], required_fields: List[str]) -> None:
        """Validate that required fields are present in the data.
        
        Args:
            data: Data dictionary to validate
            required_fields: List of required field names
            
        Raises:
            ValidationError: If a required field is missing
        """
        for field in required_fields:
            if field not in data or data[field] is None:
                error_msg = f"Required field '{field}' is missing"
                self.logger.error(error_msg)
                raise ValidationError(error_msg, field)
    
    def validate_string(self, value: str, field: str, min_length: int = 1, 
                       max_length: Optional[int] = None, pattern: Optional[str] = None) -> None:
        """Validate a string value.
        
        Args:
            value: String value to validate
            field: Field name for error reporting
            min_length: Minimum length of the string
            max_length: Maximum length of the string
            pattern: Optional regex pattern to match
            
        Raises:
            ValidationError: If validation fails
        """
        if not isinstance(value, str):
            error_msg = f"Field '{field}' must be a string"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
        
        if len(value) < min_length:
            error_msg = f"Field '{field}' must be at least {min_length} characters long"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
        
        if max_length is not None and len(value) > max_length:
            error_msg = f"Field '{field}' must be at most {max_length} characters long"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
        
        if pattern is not None and not re.match(pattern, value):
            error_msg = f"Field '{field}' does not match the required pattern"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_email(self, email: str, field: str = "email") -> None:
        """Validate an email address.
        
        Args:
            email: Email address to validate
            field: Field name for error reporting
            
        Raises:
            ValidationError: If validation fails
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        try:
            self.validate_string(email, field, min_length=5, max_length=255, pattern=pattern)
        except ValidationError as e:
            error_msg = f"Invalid email address: {str(e)}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_phone(self, phone: str, field: str = "phone") -> None:
        """Validate a phone number.
        
        Args:
            phone: Phone number to validate
            field: Field name for error reporting
            
        Raises:
            ValidationError: If validation fails
        """
        # Simple pattern for international phone numbers
        pattern = r'^\+?[0-9]{10,15}$'
        try:
            self.validate_string(phone, field, min_length=10, max_length=15, pattern=pattern)
        except ValidationError as e:
            error_msg = f"Invalid phone number: {str(e)}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_flight_number(self, flight_number: str, field: str = "flight_number") -> None:
        """Validate a flight number.
        
        Args:
            flight_number: Flight number to validate
            field: Field name for error reporting
            
        Raises:
            ValidationError: If validation fails
        """
        # Pattern for common flight number formats (e.g., AA123, AI2134)
        pattern = r'^[A-Z0-9]{2,3}[0-9]{1,4}[A-Z]?$'
        try:
            self.validate_string(flight_number, field, min_length=3, max_length=7, pattern=pattern)
        except ValidationError as e:
            error_msg = f"Invalid flight number: {str(e)}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_pnr(self, pnr: str, field: str = "pnr") -> None:
        """Validate a Passenger Name Record (PNR).
        
        Args:
            pnr: PNR to validate
            field: Field name for error reporting
            
        Raises:
            ValidationError: If validation fails
        """
        # Pattern for PNR (typically 6 alphanumeric characters)
        pattern = r'^[A-Z0-9]{6}$'
        try:
            self.validate_string(pnr, field, min_length=6, max_length=6, pattern=pattern)
        except ValidationError as e:
            error_msg = f"Invalid PNR: {str(e)}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_bag_tag(self, bag_tag: str, field: str = "bag_tag") -> None:
        """Validate a baggage tag number.
        
        Args:
            bag_tag: Baggage tag number to validate
            field: Field name for error reporting
            
        Raises:
            ValidationError: If validation fails
        """
        # Pattern for bag tag (typically 10 digits)
        pattern = r'^[0-9]{10}$'
        try:
            self.validate_string(bag_tag, field, min_length=10, max_length=10, pattern=pattern)
        except ValidationError as e:
            error_msg = f"Invalid bag tag: {str(e)}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_datetime(self, dt_str: str, field: str, 
                         format_str: str = "%Y-%m-%dT%H:%M:%S") -> None:
        """Validate a datetime string.
        
        Args:
            dt_str: Datetime string to validate
            field: Field name for error reporting
            format_str: Expected datetime format
            
        Raises:
            ValidationError: If validation fails
        """
        try:
            datetime.strptime(dt_str, format_str)
        except ValueError:
            error_msg = f"Field '{field}' must be a valid datetime in format {format_str}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_enum(self, value: Any, field: str, valid_values: List[Any]) -> None:
        """Validate that a value is one of a set of valid values.
        
        Args:
            value: Value to validate
            field: Field name for error reporting
            valid_values: List of valid values
            
        Raises:
            ValidationError: If validation fails
        """
        if value not in valid_values:
            error_msg = f"Field '{field}' must be one of: {', '.join(map(str, valid_values))}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_numeric(self, value: Union[int, float], field: str, 
                        min_value: Optional[Union[int, float]] = None,
                        max_value: Optional[Union[int, float]] = None) -> None:
        """Validate a numeric value.
        
        Args:
            value: Numeric value to validate
            field: Field name for error reporting
            min_value: Minimum allowed value
            max_value: Maximum allowed value
            
        Raises:
            ValidationError: If validation fails
        """
        if not isinstance(value, (int, float)):
            error_msg = f"Field '{field}' must be a number"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
        
        if min_value is not None and value < min_value:
            error_msg = f"Field '{field}' must be at least {min_value}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
        
        if max_value is not None and value > max_value:
            error_msg = f"Field '{field}' must be at most {max_value}"
            self.logger.error(error_msg)
            raise ValidationError(error_msg, field)
    
    def validate_custom(self, value: Any, field: str, validator: Callable[[Any], bool], 
                      error_message: str) -> None:
        """Validate a value using a custom validator function.
        
        Args:
            value: Value to validate
            field: Field name for error reporting
            validator: Custom validator function that returns True if valid
            error_message: Error message to use if validation fails
            
        Raises:
            ValidationError: If validation fails
        """
        if not validator(value):
            self.logger.error(error_message)
            raise ValidationError(error_message, field)