"""Passenger Interface module for AI Smart Airport.

This module provides interfaces for passengers to interact with the airport systems.
"""

# Import necessary modules
from .passenger_display import PassengerDisplaySystem
from .mobile_app import PassengerMobileApp
from .kiosk import PassengerKiosk
from .notification import PassengerNotificationSystem
from .interface_manager import PassengerInterfaceManager

__all__ = [
    'PassengerDisplaySystem',
    'PassengerMobileApp',
    'PassengerKiosk',
    'PassengerNotificationSystem',
    'PassengerInterfaceManager',
]