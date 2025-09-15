#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Queue Management System

This module provides functionality for managing passenger queues throughout the airport.
"""

from typing import Dict, List, Optional, Any
import uuid
from datetime import datetime

class QueueManagementSystem:
    """System for managing passenger queues throughout the airport."""
    
    def __init__(self):
        """Initialize the queue management system."""
        self.queues = {}
        self.queue_stats = {}
        
    def create_queue(self, location: str, name: str, max_capacity: int = 100) -> str:
        """Create a new queue.
        
        Args:
            location: Location of the queue
            name: Name of the queue
            max_capacity: Maximum capacity of the queue
            
        Returns:
            Queue ID
        """
        queue_id = str(uuid.uuid4())
        self.queues[queue_id] = {
            "queue_id": queue_id,
            "location": location,
            "name": name,
            "max_capacity": max_capacity,
            "current_length": 0,
            "passengers": [],
            "created_at": datetime.now(),
            "status": "active"
        }
        
        self.queue_stats[queue_id] = {
            "total_passengers": 0,
            "peak_length": 0,
            "avg_wait_time": 0,
            "total_wait_time": 0
        }
        
        return queue_id
    
    def add_passenger(self, queue_id: str, passenger_id: str) -> bool:
        """Add a passenger to a queue.
        
        Args:
            queue_id: ID of the queue
            passenger_id: ID of the passenger
            
        Returns:
            True if successful, False otherwise
        """
        if queue_id not in self.queues:
            return False
            
        queue = self.queues[queue_id]
        if queue["current_length"] >= queue["max_capacity"]:
            return False
            
        entry_time = datetime.now()
        queue["passengers"].append({
            "passenger_id": passenger_id,
            "entry_time": entry_time,
            "exit_time": None
        })
        
        queue["current_length"] += 1
        self.queue_stats[queue_id]["total_passengers"] += 1
        
        if queue["current_length"] > self.queue_stats[queue_id]["peak_length"]:
            self.queue_stats[queue_id]["peak_length"] = queue["current_length"]
            
        return True
    
    def remove_passenger(self, queue_id: str, passenger_id: str) -> bool:
        """Remove a passenger from a queue.
        
        Args:
            queue_id: ID of the queue
            passenger_id: ID of the passenger
            
        Returns:
            True if successful, False otherwise
        """
        if queue_id not in self.queues:
            return False
            
        queue = self.queues[queue_id]
        for i, passenger in enumerate(queue["passengers"]):
            if passenger["passenger_id"] == passenger_id and passenger["exit_time"] is None:
                exit_time = datetime.now()
                queue["passengers"][i]["exit_time"] = exit_time
                
                # Calculate wait time
                wait_time = (exit_time - passenger["entry_time"]).total_seconds()
                self.queue_stats[queue_id]["total_wait_time"] += wait_time
                self.queue_stats[queue_id]["avg_wait_time"] = (
                    self.queue_stats[queue_id]["total_wait_time"] / 
                    self.queue_stats[queue_id]["total_passengers"]
                )
                
                queue["current_length"] -= 1
                return True
                
        return False
    
    def get_queue_status(self, queue_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of a queue.
        
        Args:
            queue_id: ID of the queue
            
        Returns:
            Queue status or None if not found
        """
        if queue_id not in self.queues:
            return None
            
        queue = self.queues[queue_id]
        stats = self.queue_stats[queue_id]
        
        return {
            "queue_id": queue["queue_id"],
            "name": queue["name"],
            "location": queue["location"],
            "current_length": queue["current_length"],
            "capacity_percentage": (queue["current_length"] / queue["max_capacity"]) * 100,
            "avg_wait_time": stats["avg_wait_time"],
            "peak_length": stats["peak_length"],
            "total_passengers": stats["total_passengers"],
            "status": queue["status"]
        }
    
    def get_all_queues(self) -> List[Dict[str, Any]]:
        """Get status of all queues.
        
        Returns:
            List of queue statuses
        """
        return [self.get_queue_status(queue_id) for queue_id in self.queues]
    
    def get_queues_by_location(self, location: str) -> List[Dict[str, Any]]:
        """Get all queues at a specific location.
        
        Args:
            location: Location to filter by
            
        Returns:
            List of queue statuses
        """
        return [self.get_queue_status(queue_id) for queue_id in self.queues 
                if self.queues[queue_id]["location"] == location]
    
    def update_queue_status(self, queue_id: str, status: str) -> bool:
        """Update the status of a queue.
        
        Args:
            queue_id: ID of the queue
            status: New status (active, closed, maintenance)
            
        Returns:
            True if successful, False otherwise
        """
        if queue_id not in self.queues:
            return False
            
        self.queues[queue_id]["status"] = status
        return True