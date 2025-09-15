from datetime import datetime, timedelta
from typing import Dict, Optional, List, Any
from dataclasses import dataclass, field
from enum import Enum


class RoutingPriority(Enum):
    """Enum representing the priority levels for routing."""
    LOW = "LOW"  # Low priority
    NORMAL = "NORMAL"  # Normal priority
    HIGH = "HIGH"  # High priority
    URGENT = "URGENT"  # Urgent priority (e.g., tight connections)


class RoutingStrategy(Enum):
    """Enum representing the routing strategies."""
    SHORTEST_PATH = "SHORTEST_PATH"  # Route via shortest physical path
    LEAST_CONGESTED = "LEAST_CONGESTED"  # Route via least congested path
    LOAD_BALANCED = "LOAD_BALANCED"  # Balance load across available paths
    TIME_OPTIMIZED = "TIME_OPTIMIZED"  # Optimize for time
    FALLBACK = "FALLBACK"  # Fallback routing when primary routes unavailable


@dataclass
class RoutingCondition:
    """Represents a condition for applying a routing rule."""
    attribute: str  # Attribute to check (e.g., "flight.carrier", "bag.priority")
    operator: str  # Operator (e.g., "==", "!=", ">", "<", "in")
    value: Any  # Value to compare against
    
    def evaluate(self, context: Dict) -> bool:
        """Evaluate the condition against the provided context."""
        # Parse the attribute path (e.g., "flight.carrier" -> context["flight"]["carrier"])
        parts = self.attribute.split('.')
        current = context
        for part in parts:
            if part not in current:
                return False
            current = current[part]
        
        # Evaluate based on the operator
        if self.operator == "==":
            return current == self.value
        elif self.operator == "!=":
            return current != self.value
        elif self.operator == ">":
            return current > self.value
        elif self.operator == "<":
            return current < self.value
        elif self.operator == "in":
            return current in self.value
        elif self.operator == "not in":
            return current not in self.value
        else:
            raise ValueError(f"Unsupported operator: {self.operator}")


@dataclass
class RoutingAction:
    """Represents an action to take when routing."""
    action_type: str  # Type of action (e.g., "route_to", "set_priority")
    parameters: Dict  # Parameters for the action


@dataclass
class RoutingRule:
    """Represents a rule for routing baggage."""
    rule_id: str  # Unique identifier for the rule
    name: str  # Human-readable name
    conditions: List[RoutingCondition]  # Conditions that must be met
    actions: List[RoutingAction]  # Actions to take if conditions are met
    priority: int  # Rule priority (higher numbers take precedence)
    enabled: bool = True  # Whether the rule is enabled
    
    def matches(self, context: Dict) -> bool:
        """Check if all conditions match the provided context."""
        return all(condition.evaluate(context) for condition in self.conditions)


@dataclass
class RoutingPolicy:
    """Represents a policy for routing baggage through the system."""
    policy_id: str  # Unique identifier for the policy
    name: str  # Human-readable name
    description: str  # Description of the policy
    airport_code: str  # Airport this policy applies to
    rules: List[RoutingRule]  # Routing rules
    default_strategy: RoutingStrategy  # Default routing strategy
    default_priority: RoutingPriority = RoutingPriority.NORMAL  # Default priority
    effective_from: datetime = field(default_factory=datetime.now)  # When policy becomes effective
    effective_until: Optional[datetime] = None  # When policy expires
    created_by: str = "system"  # Who created the policy
    created_at: datetime = field(default_factory=datetime.now)  # When policy was created
    updated_at: Optional[datetime] = None  # When policy was last updated
    version: int = 1  # Policy version
    
    def is_active(self) -> bool:
        """Check if the policy is currently active."""
        now = datetime.now()
        if self.effective_until:
            return self.effective_from <= now <= self.effective_until
        return self.effective_from <= now
    
    def get_applicable_rules(self, context: Dict) -> List[RoutingRule]:
        """Get all rules that match the provided context, sorted by priority."""
        matching_rules = [rule for rule in self.rules if rule.enabled and rule.matches(context)]
        return sorted(matching_rules, key=lambda r: r.priority, reverse=True)
    
    def apply_policy(self, context: Dict) -> Dict:
        """Apply the policy to the provided context and return routing decisions."""
        if not self.is_active():
            return {"error": "Policy not active", "strategy": self.default_strategy.value}
        
        applicable_rules = self.get_applicable_rules(context)
        
        if not applicable_rules:
            return {
                "strategy": self.default_strategy.value,
                "priority": self.default_priority.value,
                "actions": []
            }
        
        # Apply the highest priority rule
        top_rule = applicable_rules[0]
        
        result = {
            "rule_applied": top_rule.rule_id,
            "rule_name": top_rule.name,
            "actions": []
        }
        
        # Process actions
        for action in top_rule.actions:
            result["actions"].append({
                "type": action.action_type,
                "parameters": action.parameters
            })
            
            # Set strategy and priority if specified in actions
            if action.action_type == "set_strategy" and "strategy" in action.parameters:
                result["strategy"] = action.parameters["strategy"]
            if action.action_type == "set_priority" and "priority" in action.parameters:
                result["priority"] = action.parameters["priority"]
        
        # Set defaults if not specified by actions
        if "strategy" not in result:
            result["strategy"] = self.default_strategy.value
        if "priority" not in result:
            result["priority"] = self.default_priority.value
            
        return result
    
    def to_dict(self) -> Dict:
        """Convert the policy object to a dictionary for serialization."""
        return {
            "policy_id": self.policy_id,
            "name": self.name,
            "description": self.description,
            "airport_code": self.airport_code,
            "rules": [
                {
                    "rule_id": rule.rule_id,
                    "name": rule.name,
                    "conditions": [
                        {
                            "attribute": condition.attribute,
                            "operator": condition.operator,
                            "value": condition.value
                        } for condition in rule.conditions
                    ],
                    "actions": [
                        {
                            "action_type": action.action_type,
                            "parameters": action.parameters
                        } for action in rule.actions
                    ],
                    "priority": rule.priority,
                    "enabled": rule.enabled
                } for rule in self.rules
            ],
            "default_strategy": self.default_strategy.value,
            "default_priority": self.default_priority.value,
            "effective_from": self.effective_from.isoformat(),
            "effective_until": self.effective_until.isoformat() if self.effective_until else None,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "version": self.version
        }