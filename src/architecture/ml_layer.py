from typing import Dict, List, Optional, Any, Tuple, Union, Callable
from dataclasses import dataclass, field
import logging
import json
from datetime import datetime, timedelta
import uuid
import threading
import time
import random
import numpy as np
from enum import Enum, auto

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class ModelType(Enum):
    """Types of machine learning models in the system."""
    JAM_PREDICTION = auto()
    CONGESTION_FORECAST = auto()
    ETA_PREDICTION = auto()
    READ_RATE_IMPROVEMENT = auto()
    PREDICTIVE_MAINTENANCE = auto()
    TRANSFER_SUCCESS = auto()


class ModelStatus(Enum):
    """Status of a machine learning model."""
    LOADING = auto()
    READY = auto()
    TRAINING = auto()
    ERROR = auto()
    INACTIVE = auto()


@dataclass
class ModelMetrics:
    """Metrics for evaluating model performance."""
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    auc: Optional[float] = None
    mae: Optional[float] = None
    rmse: Optional[float] = None
    r2: Optional[float] = None
    inference_time_ms: Optional[float] = None
    last_updated: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary."""
        return {
            "accuracy": self.accuracy,
            "precision": self.precision,
            "recall": self.recall,
            "f1_score": self.f1_score,
            "auc": self.auc,
            "mae": self.mae,
            "rmse": self.rmse,
            "r2": self.r2,
            "inference_time_ms": self.inference_time_ms,
            "last_updated": self.last_updated.isoformat() if self.last_updated else None
        }


@dataclass
class ModelConfig:
    """Configuration for a machine learning model."""
    model_type: ModelType
    version: str
    description: str
    features: List[str]
    hyperparameters: Dict[str, Any] = field(default_factory=dict)
    threshold: float = 0.5  # For classification models
    batch_size: int = 32
    update_frequency_minutes: int = 60
    enable_online_learning: bool = False
    enable_feature_store: bool = True
    enable_model_monitoring: bool = True
    enable_explainability: bool = False
    airport_code: Optional[str] = None  # For airport-specific models

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary."""
        return {
            "model_type": self.model_type.name,
            "version": self.version,
            "description": self.description,
            "features": self.features,
            "hyperparameters": self.hyperparameters,
            "threshold": self.threshold,
            "batch_size": self.batch_size,
            "update_frequency_minutes": self.update_frequency_minutes,
            "enable_online_learning": self.enable_online_learning,
            "enable_feature_store": self.enable_feature_store,
            "enable_model_monitoring": self.enable_model_monitoring,
            "enable_explainability": self.enable_explainability,
            "airport_code": self.airport_code
        }


class BaseModel:
    """Base class for all machine learning models."""
    
    def __init__(self, config: ModelConfig):
        self.config = config
        self.model_id = f"{config.model_type.name.lower()}-{uuid.uuid4().hex[:8]}"
        self.status = ModelStatus.LOADING
        self.metrics = ModelMetrics()
        self.last_trained = None
        self.last_inference = None
        self.logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        
    def load(self) -> bool:
        """Load the model from storage."""
        self.logger.info(f"Loading model {self.model_id}")
        # In a real implementation, this would load the actual model
        time.sleep(1)  # Simulate loading time
        self.status = ModelStatus.READY
        return True
        
    def predict(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Make a prediction using the model."""
        if self.status != ModelStatus.READY:
            self.logger.error(f"Cannot predict: Model {self.model_id} is not ready")
            return {"error": f"Model not ready, current status: {self.status.name}"}
            
        start_time = time.time()
        # In a real implementation, this would use the actual model for prediction
        prediction = self._simulate_prediction(features)
        end_time = time.time()
        
        # Update metrics
        self.metrics.inference_time_ms = (end_time - start_time) * 1000
        self.last_inference = datetime.now()
        
        return prediction
        
    def train(self, training_data: List[Dict[str, Any]]) -> bool:
        """Train the model with new data."""
        if self.status == ModelStatus.TRAINING:
            self.logger.warning(f"Model {self.model_id} is already training")
            return False
            
        self.logger.info(f"Training model {self.model_id} with {len(training_data)} samples")
        self.status = ModelStatus.TRAINING
        
        # In a real implementation, this would train the actual model
        time.sleep(2)  # Simulate training time
        
        # Update metrics and status
        self._simulate_metrics_update()
        self.last_trained = datetime.now()
        self.status = ModelStatus.READY
        
        return True
        
    def _simulate_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate a prediction for the given features."""
        # This method should be overridden by subclasses
        return {"error": "Not implemented"}
        
    def _simulate_metrics_update(self) -> None:
        """Simulate updating model metrics after training."""
        # This method should be overridden by subclasses
        pass
        
    def get_info(self) -> Dict[str, Any]:
        """Get information about the model."""
        return {
            "model_id": self.model_id,
            "model_type": self.config.model_type.name,
            "version": self.config.version,
            "description": self.config.description,
            "status": self.status.name,
            "metrics": self.metrics.to_dict(),
            "last_trained": self.last_trained.isoformat() if self.last_trained else None,
            "last_inference": self.last_inference.isoformat() if self.last_inference else None,
            "config": self.config.to_dict()
        }


class JamPredictionModel(BaseModel):
    """Model for predicting conveyor belt jams."""
    
    def _simulate_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate a jam prediction."""
        # Check if required features are present
        required_features = ["motor_current", "belt_speed", "photo_eye_block_time", "temperature", "vibration"]
        for feature in required_features:
            if feature not in features:
                return {"error": f"Missing required feature: {feature}"}
                
        # Simulate prediction logic
        # In a real implementation, this would use a trained model
        motor_current = features.get("motor_current", 0)
        belt_speed = features.get("belt_speed", 0)
        photo_eye_block_time = features.get("photo_eye_block_time", 0)
        temperature = features.get("temperature", 0)
        vibration = features.get("vibration", 0)
        
        # Simple heuristic for simulation
        jam_score = (
            0.3 * (motor_current / 10) +
            0.2 * (1 - belt_speed / 100) +
            0.2 * (photo_eye_block_time / 5) +
            0.15 * (temperature / 80) +
            0.15 * (vibration / 10)
        )
        
        # Add some randomness
        jam_score = min(1.0, max(0.0, jam_score + random.uniform(-0.1, 0.1)))
        
        # Determine prediction
        jam_predicted = jam_score > self.config.threshold
        time_to_jam = None
        if jam_predicted:
            # Estimate time to jam in minutes
            time_to_jam = max(1, int(10 * (1 - jam_score)))
            
        return {
            "jam_probability": jam_score,
            "jam_predicted": jam_predicted,
            "time_to_jam_minutes": time_to_jam,
            "confidence": 0.7 + 0.2 * abs(jam_score - 0.5) * 2,  # Higher confidence when score is far from threshold
            "features_importance": {
                "motor_current": 0.3,
                "belt_speed": 0.2,
                "photo_eye_block_time": 0.2,
                "temperature": 0.15,
                "vibration": 0.15
            }
        }
        
    def _simulate_metrics_update(self) -> None:
        """Simulate updating model metrics after training."""
        self.metrics.accuracy = random.uniform(0.85, 0.95)
        self.metrics.precision = random.uniform(0.80, 0.90)
        self.metrics.recall = random.uniform(0.75, 0.85)
        self.metrics.f1_score = 2 * (self.metrics.precision * self.metrics.recall) / (self.metrics.precision + self.metrics.recall)
        self.metrics.auc = random.uniform(0.85, 0.95)
        self.metrics.inference_time_ms = random.uniform(5, 20)
        self.metrics.last_updated = datetime.now()


class CongestionForecastModel(BaseModel):
    """Model for forecasting congestion in the baggage handling system."""
    
    def _simulate_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate a congestion forecast."""
        # Check if required features are present
        required_features = ["zone_throughput", "queue_length", "recent_dwell_times", "flight_schedule"]
        for feature in required_features:
            if feature not in features:
                return {"error": f"Missing required feature: {feature}"}
                
        # Simulate prediction logic
        zone_throughput = features.get("zone_throughput", {})
        queue_length = features.get("queue_length", {})
        recent_dwell_times = features.get("recent_dwell_times", {})
        flight_schedule = features.get("flight_schedule", [])
        
        # Generate congestion forecasts for each zone
        forecasts = {}
        for zone_id, throughput in zone_throughput.items():
            # Get queue length and dwell time for this zone
            zone_queue = queue_length.get(zone_id, 0)
            zone_dwell = recent_dwell_times.get(zone_id, 0)
            
            # Simple heuristic for simulation
            base_congestion = (
                0.4 * (throughput / 100) +
                0.4 * (zone_queue / 50) +
                0.2 * (zone_dwell / 60)
            )
            
            # Factor in upcoming flights
            flight_factor = 0
            now = datetime.now()
            for flight in flight_schedule:
                departure_time = datetime.fromisoformat(flight.get("departure_time", now.isoformat()))
                time_diff = (departure_time - now).total_seconds() / 3600  # Hours
                if 0 < time_diff < 2:  # Flights departing within 2 hours
                    flight_factor += 0.1 * (1 - time_diff / 2)
                    
            # Calculate final congestion score
            congestion_score = min(1.0, base_congestion + flight_factor + random.uniform(-0.1, 0.1))
            
            # Generate forecast for different time horizons
            forecasts[zone_id] = {
                "current": congestion_score,
                "15min": min(1.0, congestion_score + random.uniform(-0.15, 0.15)),
                "30min": min(1.0, congestion_score + random.uniform(-0.2, 0.2)),
                "60min": min(1.0, congestion_score + random.uniform(-0.3, 0.3))
            }
            
        return {
            "zone_forecasts": forecasts,
            "system_load": sum(f["current"] for f in forecasts.values()) / len(forecasts) if forecasts else 0,
            "hotspots": [zone_id for zone_id, forecast in forecasts.items() if forecast["current"] > 0.7],
            "confidence": 0.8
        }
        
    def _simulate_metrics_update(self) -> None:
        """Simulate updating model metrics after training."""
        self.metrics.mae = random.uniform(0.05, 0.15)
        self.metrics.rmse = random.uniform(0.08, 0.18)
        self.metrics.r2 = random.uniform(0.7, 0.85)
        self.metrics.inference_time_ms = random.uniform(10, 30)
        self.metrics.last_updated = datetime.now()


class ETAPredictionModel(BaseModel):
    """Model for predicting baggage ETAs through the system."""
    
    def _simulate_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate an ETA prediction."""
        # Check if required features are present
        required_features = ["current_location", "destination", "system_load", "bag_priority"]
        for feature in required_features:
            if feature not in features:
                return {"error": f"Missing required feature: {feature}"}
                
        # Simulate prediction logic
        current_location = features.get("current_location", "")
        destination = features.get("destination", "")
        system_load = features.get("system_load", 0.5)
        bag_priority = features.get("bag_priority", "normal")
        
        # Base transit time in minutes
        base_times = {
            "check_in_to_screening": 5,
            "screening_to_sortation": 3,
            "sortation_to_makeup": 4,
            "makeup_to_loading": 10,
            "transfer_to_sortation": 8
        }
        
        # Determine path and calculate ETA
        path = []
        total_time = 0
        
        if current_location == "check_in":
            path = ["check_in", "screening", "sortation", "makeup", "loading"]
            total_time = (
                base_times["check_in_to_screening"] +
                base_times["screening_to_sortation"] +
                base_times["sortation_to_makeup"] +
                base_times["makeup_to_loading"]
            )
        elif current_location == "transfer":
            path = ["transfer", "sortation", "makeup", "loading"]
            total_time = (
                base_times["transfer_to_sortation"] +
                base_times["sortation_to_makeup"] +
                base_times["makeup_to_loading"]
            )
        elif current_location == "screening":
            path = ["screening", "sortation", "makeup", "loading"]
            total_time = (
                base_times["screening_to_sortation"] +
                base_times["sortation_to_makeup"] +
                base_times["makeup_to_loading"]
            )
        elif current_location == "sortation":
            path = ["sortation", "makeup", "loading"]
            total_time = (
                base_times["sortation_to_makeup"] +
                base_times["makeup_to_loading"]
            )
        elif current_location == "makeup":
            path = ["makeup", "loading"]
            total_time = base_times["makeup_to_loading"]
        else:
            return {"error": f"Unknown location: {current_location}"}
            
        # Adjust for system load
        load_factor = 1 + system_load  # 1.0 to 2.0
        total_time *= load_factor
        
        # Adjust for priority
        if bag_priority == "high":
            total_time *= 0.8  # 20% faster
        elif bag_priority == "low":
            total_time *= 1.2  # 20% slower
            
        # Add some randomness
        total_time *= random.uniform(0.9, 1.1)
        
        # Calculate ETA
        now = datetime.now()
        eta = now + timedelta(minutes=total_time)
        
        # Calculate quantiles for uncertainty
        p50 = eta
        p10 = eta - timedelta(minutes=total_time * 0.1)
        p90 = eta + timedelta(minutes=total_time * 0.2)
        
        return {
            "eta": eta.isoformat(),
            "p10": p10.isoformat(),
            "p50": p50.isoformat(),
            "p90": p90.isoformat(),
            "total_minutes": total_time,
            "path": path,
            "confidence": 0.85
        }
        
    def _simulate_metrics_update(self) -> None:
        """Simulate updating model metrics after training."""
        self.metrics.mae = random.uniform(1.5, 3.0)  # Minutes
        self.metrics.rmse = random.uniform(2.0, 4.0)  # Minutes
        self.metrics.r2 = random.uniform(0.75, 0.9)
        self.metrics.inference_time_ms = random.uniform(5, 15)
        self.metrics.last_updated = datetime.now()


class ReadRateImprovementModel(BaseModel):
    """Model for improving tag read rates and auto-recoding."""
    
    def _simulate_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate a tag read prediction."""
        # Check if required features are present
        required_features = ["tag_image", "tag_type"]
        for feature in required_features:
            if feature not in features:
                return {"error": f"Missing required feature: {feature}"}
                
        # Simulate prediction logic
        tag_type = features.get("tag_type", "")
        image_quality = features.get("image_quality", random.uniform(0.5, 1.0))
        
        # Simple heuristic for simulation
        read_success_prob = image_quality * 0.9
        
        # Adjust based on tag type
        if tag_type == "IATA_2D":
            read_success_prob *= 1.1  # Better for 2D barcodes
        elif tag_type == "RFID":
            read_success_prob *= 1.2  # Best for RFID
        elif tag_type == "LEGACY_1D":
            read_success_prob *= 0.9  # Worse for legacy 1D barcodes
            
        # Cap at 1.0
        read_success_prob = min(1.0, read_success_prob)
        
        # Determine if read is successful
        read_success = random.random() < read_success_prob
        
        # Generate decoded tag if successful
        decoded_tag = None
        confidence = None
        if read_success:
            decoded_tag = f"TAG{uuid.uuid4().hex[:6]}"
            confidence = read_success_prob * random.uniform(0.9, 1.0)
            
        return {
            "read_success": read_success,
            "decoded_tag": decoded_tag,
            "confidence": confidence,
            "quality_score": image_quality,
            "reprint_recommended": image_quality < 0.7
        }
        
    def _simulate_metrics_update(self) -> None:
        """Simulate updating model metrics after training."""
        self.metrics.accuracy = random.uniform(0.92, 0.98)
        self.metrics.precision = random.uniform(0.90, 0.98)
        self.metrics.recall = random.uniform(0.88, 0.96)
        self.metrics.f1_score = 2 * (self.metrics.precision * self.metrics.recall) / (self.metrics.precision + self.metrics.recall)
        self.metrics.inference_time_ms = random.uniform(20, 50)  # Image processing is slower
        self.metrics.last_updated = datetime.now()


class PredictiveMaintenanceModel(BaseModel):
    """Model for predictive maintenance of baggage handling equipment."""
    
    def _simulate_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate a maintenance prediction."""
        # Check if required features are present
        required_features = ["device_id", "device_type", "motor_current", "vibration", "temperature"]
        for feature in required_features:
            if feature not in features:
                return {"error": f"Missing required feature: {feature}"}
                
        # Simulate prediction logic
        device_type = features.get("device_type", "")
        motor_current = features.get("motor_current", 0)
        vibration = features.get("vibration", 0)
        temperature = features.get("temperature", 0)
        run_hours = features.get("run_hours", 0)
        
        # Simple heuristic for simulation
        failure_score = (
            0.3 * (motor_current / 10) +
            0.3 * (vibration / 10) +
            0.2 * (temperature / 80) +
            0.2 * (run_hours / 5000)
        )
        
        # Add some randomness
        failure_score = min(1.0, max(0.0, failure_score + random.uniform(-0.1, 0.1)))
        
        # Determine prediction
        maintenance_needed = failure_score > self.config.threshold
        time_to_failure = None
        if maintenance_needed:
            # Estimate time to failure in hours
            time_to_failure = max(1, int(100 * (1 - failure_score)))
            
        # Determine component most likely to fail
        components = ["motor", "belt", "roller", "bearing", "drive"]
        component_scores = {
            "motor": 0.2 * motor_current + 0.1 * temperature,
            "belt": 0.2 * vibration + 0.1 * run_hours / 5000,
            "roller": 0.15 * vibration + 0.15 * run_hours / 5000,
            "bearing": 0.3 * vibration + 0.1 * temperature,
            "drive": 0.2 * motor_current + 0.1 * vibration
        }
        failing_component = max(component_scores, key=component_scores.get)
            
        return {
            "failure_probability": failure_score,
            "maintenance_needed": maintenance_needed,
            "time_to_failure_hours": time_to_failure,
            "failing_component": failing_component,
            "component_scores": component_scores,
            "recommended_action": "replace" if failure_score > 0.7 else "inspect",
            "confidence": 0.7 + 0.2 * abs(failure_score - 0.5) * 2
        }
        
    def _simulate_metrics_update(self) -> None:
        """Simulate updating model metrics after training."""
        self.metrics.accuracy = random.uniform(0.80, 0.90)
        self.metrics.precision = random.uniform(0.75, 0.85)
        self.metrics.recall = random.uniform(0.70, 0.80)
        self.metrics.f1_score = 2 * (self.metrics.precision * self.metrics.recall) / (self.metrics.precision + self.metrics.recall)
        self.metrics.inference_time_ms = random.uniform(10, 25)
        self.metrics.last_updated = datetime.now()


class TransferSuccessModel(BaseModel):
    """Model for predicting transfer bag success and optimizing routing."""
    
    def _simulate_prediction(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate a transfer success prediction."""
        # Check if required features are present
        required_features = ["inbound_arrival", "connection_time", "distance_to_gate", "system_load"]
        for feature in required_features:
            if feature not in features:
                return {"error": f"Missing required feature: {feature}"}
                
        # Simulate prediction logic
        inbound_arrival = features.get("inbound_arrival", "")
        connection_time = features.get("connection_time", 0)  # Minutes
        distance_to_gate = features.get("distance_to_gate", 0)  # Meters
        system_load = features.get("system_load", 0.5)
        
        # Simple heuristic for simulation
        # Base success probability based on connection time
        if connection_time < 30:
            base_success = 0.3  # Very tight connection
        elif connection_time < 45:
            base_success = 0.6  # Tight connection
        elif connection_time < 60:
            base_success = 0.8  # Standard connection
        else:
            base_success = 0.95  # Comfortable connection
            
        # Adjust for distance to gate
        distance_factor = 1 - (distance_to_gate / 2000)  # Assume max distance is 2km
        distance_factor = max(0.7, distance_factor)  # Cap the penalty
        
        # Adjust for system load
        load_factor = 1 - (system_load * 0.3)  # Higher load reduces success probability
        
        # Calculate final success probability
        success_prob = base_success * distance_factor * load_factor
        success_prob = min(1.0, max(0.0, success_prob))
        
        # Determine if transfer will succeed
        transfer_success = success_prob > self.config.threshold
        
        # Calculate estimated processing time
        processing_time = (
            10 +  # Base processing time
            distance_to_gate / 50 +  # Distance factor (50m/min)
            system_load * 15  # Load factor
        )
        
        # Determine priority level
        if connection_time < processing_time * 1.2:
            priority = "critical"
        elif connection_time < processing_time * 1.5:
            priority = "high"
        elif connection_time < processing_time * 2.0:
            priority = "medium"
        else:
            priority = "normal"
            
        return {
            "transfer_success_probability": success_prob,
            "transfer_will_succeed": transfer_success,
            "estimated_processing_time": processing_time,
            "recommended_priority": priority,
            "recommended_route": "express" if priority in ["critical", "high"] else "standard",
            "confidence": 0.75 + 0.2 * abs(success_prob - 0.5) * 2
        }
        
    def _simulate_metrics_update(self) -> None:
        """Simulate updating model metrics after training."""
        self.metrics.accuracy = random.uniform(0.85, 0.95)
        self.metrics.precision = random.uniform(0.80, 0.90)
        self.metrics.recall = random.uniform(0.75, 0.85)
        self.metrics.f1_score = 2 * (self.metrics.precision * self.metrics.recall) / (self.metrics.precision + self.metrics.recall)
        self.metrics.inference_time_ms = random.uniform(5, 15)
        self.metrics.last_updated = datetime.now()


class FeatureStore:
    """Store for managing feature vectors used by ML models."""
    
    def __init__(self):
        self.features: Dict[str, Dict[str, Any]] = {}
        self.logger = logging.getLogger(f"{__name__}.FeatureStore")
        
    def store_features(self, entity_id: str, feature_values: Dict[str, Any]) -> bool:
        """Store features for an entity."""
        if entity_id not in self.features:
            self.features[entity_id] = {}
            
        # Update features
        for feature_name, value in feature_values.items():
            self.features[entity_id][feature_name] = value
            
        # Add timestamp
        self.features[entity_id]["last_updated"] = datetime.now().isoformat()
        
        self.logger.debug(f"Stored features for entity {entity_id}")
        return True
        
    def get_features(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Get features for an entity."""
        if entity_id not in self.features:
            return None
            
        return self.features[entity_id].copy()
        
    def get_feature_vector(self, entity_id: str, feature_names: List[str]) -> Optional[Dict[str, Any]]:
        """Get a specific set of features for an entity."""
        if entity_id not in self.features:
            return None
            
        result = {}
        for feature_name in feature_names:
            if feature_name in self.features[entity_id]:
                result[feature_name] = self.features[entity_id][feature_name]
            else:
                self.logger.warning(f"Feature {feature_name} not found for entity {entity_id}")
                
        return result if result else None
        
    def delete_features(self, entity_id: str) -> bool:
        """Delete features for an entity."""
        if entity_id in self.features:
            del self.features[entity_id]
            self.logger.debug(f"Deleted features for entity {entity_id}")
            return True
        return False


class ModelRegistry:
    """Registry for managing machine learning models."""
    
    def __init__(self):
        self.models: Dict[str, BaseModel] = {}
        self.logger = logging.getLogger(f"{__name__}.ModelRegistry")
        
    def register_model(self, model: BaseModel) -> bool:
        """Register a model in the registry."""
        model_id = model.model_id
        if model_id in self.models:
            self.logger.warning(f"Model {model_id} already exists in registry")
            return False
            
        self.models[model_id] = model
        self.logger.info(f"Registered model {model_id} in registry")
        return True
        
    def get_model(self, model_id: str) -> Optional[BaseModel]:
        """Get a model from the registry."""
        if model_id not in self.models:
            self.logger.warning(f"Model {model_id} not found in registry")
            return None
            
        return self.models[model_id]
        
    def get_models_by_type(self, model_type: ModelType) -> List[BaseModel]:
        """Get all models of a specific type."""
        return [model for model in self.models.values() if model.config.model_type == model_type]
        
    def get_latest_model(self, model_type: ModelType, airport_code: Optional[str] = None) -> Optional[BaseModel]:
        """Get the latest model of a specific type for an airport."""
        matching_models = []
        for model in self.models.values():
            if model.config.model_type == model_type:
                if airport_code is None or model.config.airport_code == airport_code:
                    matching_models.append(model)
                    
        if not matching_models:
            return None
            
        # Sort by version (assuming semantic versioning)
        matching_models.sort(key=lambda m: m.config.version, reverse=True)
        return matching_models[0]
        
    def unregister_model(self, model_id: str) -> bool:
        """Unregister a model from the registry."""
        if model_id in self.models:
            del self.models[model_id]
            self.logger.info(f"Unregistered model {model_id} from registry")
            return True
        return False
        
    def list_models(self) -> List[Dict[str, Any]]:
        """List all models in the registry."""
        return [model.get_info() for model in self.models.values()]


class MLLayer:
    """Machine learning layer for the baggage handling system."""
    
    def __init__(self):
        self.model_registry = ModelRegistry()
        self.feature_store = FeatureStore()
        self.logger = logging.getLogger(f"{__name__}.MLLayer")
        
    def initialize(self) -> bool:
        """Initialize the ML layer."""
        self.logger.info("Initializing ML layer")
        
        # Create and register standard models
        self._create_standard_models()
        
        self.logger.info("ML layer initialized successfully")
        return True
        
    def shutdown(self) -> None:
        """Shut down the ML layer."""
        self.logger.info("Shutting down ML layer")
        
    def _create_standard_models(self) -> None:
        """Create and register standard models for the baggage handling system."""
        # Jam Prediction Model
        jam_config = ModelConfig(
            model_type=ModelType.JAM_PREDICTION,
            version="1.0.0",
            description="Predicts conveyor belt jams based on sensor readings",
            features=["motor_current", "belt_speed", "photo_eye_block_time", "temperature", "vibration"],
            hyperparameters={
                "n_estimators": 100,
                "max_depth": 10,
                "learning_rate": 0.1
            },
            threshold=0.6
        )
        jam_model = JamPredictionModel(jam_config)
        jam_model.load()
        self.model_registry.register_model(jam_model)
        
        # Congestion Forecast Model
        congestion_config = ModelConfig(
            model_type=ModelType.CONGESTION_FORECAST,
            version="1.0.0",
            description="Forecasts congestion in different zones of the baggage handling system",
            features=["zone_throughput", "queue_length", "recent_dwell_times", "flight_schedule"],
            hyperparameters={
                "n_estimators": 150,
                "max_depth": 8,
                "learning_rate": 0.05
            }
        )
        congestion_model = CongestionForecastModel(congestion_config)
        congestion_model.load()
        self.model_registry.register_model(congestion_model)
        
        # ETA Prediction Model
        eta_config = ModelConfig(
            model_type=ModelType.ETA_PREDICTION,
            version="1.0.0",
            description="Predicts baggage ETAs through the system",
            features=["current_location", "destination", "system_load", "bag_priority"],
            hyperparameters={
                "n_estimators": 100,
                "max_depth": 6,
                "learning_rate": 0.1
            }
        )
        eta_model = ETAPredictionModel(eta_config)
        eta_model.load()
        self.model_registry.register_model(eta_model)
        
        # Read Rate Improvement Model
        read_rate_config = ModelConfig(
            model_type=ModelType.READ_RATE_IMPROVEMENT,
            version="1.0.0",
            description="Improves tag read rates and performs auto-recoding",
            features=["tag_image", "tag_type", "image_quality"],
            hyperparameters={
                "backbone": "resnet50",
                "image_size": 224,
                "batch_size": 16
            },
            threshold=0.7
        )
        read_rate_model = ReadRateImprovementModel(read_rate_config)
        read_rate_model.load()
        self.model_registry.register_model(read_rate_model)
        
        # Predictive Maintenance Model
        maintenance_config = ModelConfig(
            model_type=ModelType.PREDICTIVE_MAINTENANCE,
            version="1.0.0",
            description="Predicts maintenance needs for baggage handling equipment",
            features=["device_id", "device_type", "motor_current", "vibration", "temperature", "run_hours"],
            hyperparameters={
                "n_estimators": 200,
                "max_depth": 12,
                "learning_rate": 0.05
            },
            threshold=0.65
        )
        maintenance_model = PredictiveMaintenanceModel(maintenance_config)
        maintenance_model.load()
        self.model_registry.register_model(maintenance_model)
        
        # Transfer Success Model
        transfer_config = ModelConfig(
            model_type=ModelType.TRANSFER_SUCCESS,
            version="1.0.0",
            description="Predicts transfer bag success and optimizes routing",
            features=["inbound_arrival", "connection_time", "distance_to_gate", "system_load"],
            hyperparameters={
                "n_estimators": 120,
                "max_depth": 8,
                "learning_rate": 0.08
            },
            threshold=0.5
        )
        transfer_model = TransferSuccessModel(transfer_config)
        transfer_model.load()
        self.model_registry.register_model(transfer_model)
        
    def predict_jam(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Predict conveyor belt jams."""
        model = self.model_registry.get_latest_model(ModelType.JAM_PREDICTION)
        if not model:
            return {"error": "Jam prediction model not found"}
            
        return model.predict(features)
        
    def predict_congestion(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Predict congestion in the baggage handling system."""
        model = self.model_registry.get_latest_model(ModelType.CONGESTION_FORECAST)
        if not model:
            return {"error": "Congestion forecast model not found"}
            
        return model.predict(features)
        
    def predict_eta(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Predict baggage ETA through the system."""
        model = self.model_registry.get_latest_model(ModelType.ETA_PREDICTION)
        if not model:
            return {"error": "ETA prediction model not found"}
            
        return model.predict(features)
        
    def improve_read_rate(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Improve tag read rates and perform auto-recoding."""
        model = self.model_registry.get_latest_model(ModelType.READ_RATE_IMPROVEMENT)
        if not model:
            return {"error": "Read rate improvement model not found"}
            
        return model.predict(features)
        
    def predict_maintenance(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Predict maintenance needs for baggage handling equipment."""
        model = self.model_registry.get_latest_model(ModelType.PREDICTIVE_MAINTENANCE)
        if not model:
            return {"error": "Predictive maintenance model not found"}
            
        return model.predict(features)
        
    def predict_transfer_success(self, features: Dict[str, Any]) -> Dict[str, Any]:
        """Predict transfer bag success and optimize routing."""
        model = self.model_registry.get_latest_model(ModelType.TRANSFER_SUCCESS)
        if not model:
            return {"error": "Transfer success model not found"}
            
        return model.predict(features)
        
    def store_entity_features(self, entity_type: str, entity_id: str, features: Dict[str, Any]) -> bool:
        """Store features for an entity."""
        full_id = f"{entity_type}:{entity_id}"
        return self.feature_store.store_features(full_id, features)
        
    def get_entity_features(self, entity_type: str, entity_id: str) -> Optional[Dict[str, Any]]:
        """Get features for an entity."""
        full_id = f"{entity_type}:{entity_id}"
        return self.feature_store.get_features(full_id)
        
    def train_model(self, model_id: str, training_data: List[Dict[str, Any]]) -> bool:
        """Train a model with new data."""
        model = self.model_registry.get_model(model_id)
        if not model:
            self.logger.error(f"Model {model_id} not found")
            return False
            
        return model.train(training_data)
        
    def get_model_info(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a model."""
        model = self.model_registry.get_model(model_id)
        if not model:
            return None
            
        return model.get_info()
        
    def list_models(self) -> List[Dict[str, Any]]:
        """List all models in the registry."""
        return self.model_registry.list_models()