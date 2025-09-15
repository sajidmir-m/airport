from enum import Enum
from datetime import datetime, date
from typing import Dict, List, Optional
import uuid


class PerformanceRating(Enum):
    """Enum representing different performance ratings."""
    OUTSTANDING = 5
    EXCEEDS_EXPECTATIONS = 4
    MEETS_EXPECTATIONS = 3
    NEEDS_IMPROVEMENT = 2
    UNSATISFACTORY = 1


class PerformanceReview:
    """Class representing a performance review for a staff member."""

    def __init__(self, staff_id: str, reviewer_id: str, review_date: date = None,
                 review_period_start: date = None, review_period_end: date = None):
        """
        Initialize a new performance review.
        
        Args:
            staff_id: ID of the staff member being reviewed
            reviewer_id: ID of the reviewer
            review_date: Date of the review (defaults to today)
            review_period_start: Start date of the review period
            review_period_end: End date of the review period
        """
        self.review_id = str(uuid.uuid4())
        self.staff_id = staff_id
        self.reviewer_id = reviewer_id
        self.review_date = review_date or date.today()
        self.review_period_start = review_period_start
        self.review_period_end = review_period_end
        self.created_date = datetime.now()
        self.last_modified = self.created_date
        self.status = "Draft"  # Draft, In Progress, Completed, Approved
        
        # Performance categories and ratings
        self.ratings = {}
        self.overall_rating = None
        
        # Comments and feedback
        self.strengths = []
        self.areas_for_improvement = []
        self.reviewer_comments = ""
        self.staff_comments = ""
        
        # Goals and objectives
        self.previous_goals = []
        self.previous_goals_achievements = []
        self.new_goals = []
        
        # Development plan
        self.development_plan = []
        
        # Signatures
        self.reviewer_signature = None
        self.reviewer_signature_date = None
        self.staff_signature = None
        self.staff_signature_date = None
        self.manager_signature = None
        self.manager_signature_date = None

    def add_rating(self, category: str, rating: PerformanceRating, comments: str = None) -> None:
        """
        Add a rating for a specific performance category.
        
        Args:
            category: Performance category
            rating: Rating (from PerformanceRating enum)
            comments: Comments about the rating
        """
        self.ratings[category] = {
            "rating": rating,
            "value": rating.value,
            "comments": comments
        }
        self.last_modified = datetime.now()

    def calculate_overall_rating(self) -> float:
        """
        Calculate the overall performance rating.
        
        Returns:
            Overall rating as a float
        """
        if not self.ratings:
            return 0.0
        
        total = sum(r["value"] for r in self.ratings.values())
        average = total / len(self.ratings)
        self.overall_rating = round(average, 2)
        self.last_modified = datetime.now()
        return self.overall_rating

    def add_strength(self, strength: str) -> None:
        """
        Add a strength to the review.
        
        Args:
            strength: Strength description
        """
        self.strengths.append(strength)
        self.last_modified = datetime.now()

    def add_area_for_improvement(self, area: str) -> None:
        """
        Add an area for improvement to the review.
        
        Args:
            area: Area for improvement description
        """
        self.areas_for_improvement.append(area)
        self.last_modified = datetime.now()

    def set_reviewer_comments(self, comments: str) -> None:
        """
        Set the reviewer's comments.
        
        Args:
            comments: Reviewer's comments
        """
        self.reviewer_comments = comments
        self.last_modified = datetime.now()

    def set_staff_comments(self, comments: str) -> None:
        """
        Set the staff member's comments.
        
        Args:
            comments: Staff member's comments
        """
        self.staff_comments = comments
        self.last_modified = datetime.now()

    def add_previous_goal(self, goal: str, achievement_status: str = None) -> None:
        """
        Add a previous goal and its achievement status.
        
        Args:
            goal: Goal description
            achievement_status: Status of goal achievement
        """
        self.previous_goals.append(goal)
        if achievement_status:
            self.previous_goals_achievements.append(achievement_status)
        self.last_modified = datetime.now()

    def add_new_goal(self, goal: str, target_date: date = None, 
                    metrics: str = None) -> None:
        """
        Add a new goal for the next review period.
        
        Args:
            goal: Goal description
            target_date: Target date for goal completion
            metrics: Metrics to measure goal achievement
        """
        new_goal = {
            "goal": goal,
            "target_date": target_date,
            "metrics": metrics
        }
        self.new_goals.append(new_goal)
        self.last_modified = datetime.now()

    def add_development_item(self, area: str, action: str, 
                           target_date: date = None) -> None:
        """
        Add an item to the development plan.
        
        Args:
            area: Development area
            action: Action to be taken
            target_date: Target date for completion
        """
        development_item = {
            "area": area,
            "action": action,
            "target_date": target_date
        }
        self.development_plan.append(development_item)
        self.last_modified = datetime.now()

    def update_status(self, status: str) -> None:
        """
        Update the status of the review.
        
        Args:
            status: New status
        """
        valid_statuses = ["Draft", "In Progress", "Completed", "Approved"]
        if status in valid_statuses:
            self.status = status
            self.last_modified = datetime.now()

    def sign_reviewer(self, signature: str = None) -> None:
        """
        Add the reviewer's signature.
        
        Args:
            signature: Reviewer's signature (defaults to reviewer_id)
        """
        self.reviewer_signature = signature or self.reviewer_id
        self.reviewer_signature_date = datetime.now()
        self.last_modified = datetime.now()

    def sign_staff(self, signature: str = None) -> None:
        """
        Add the staff member's signature.
        
        Args:
            signature: Staff member's signature (defaults to staff_id)
        """
        self.staff_signature = signature or self.staff_id
        self.staff_signature_date = datetime.now()
        self.last_modified = datetime.now()

    def sign_manager(self, manager_id: str, signature: str = None) -> None:
        """
        Add the manager's signature.
        
        Args:
            manager_id: ID of the manager
            signature: Manager's signature (defaults to manager_id)
        """
        self.manager_signature = signature or manager_id
        self.manager_signature_date = datetime.now()
        self.last_modified = datetime.now()

    def is_complete(self) -> bool:
        """
        Check if the review is complete.
        
        Returns:
            True if the review is complete, False otherwise
        """
        return (self.status == "Completed" or self.status == "Approved") and \
               self.overall_rating is not None and \
               self.reviewer_signature is not None

    def to_dict(self) -> Dict:
        """
        Convert the performance review object to a dictionary.
        
        Returns:
            Dictionary representation of the performance review
        """
        return {
            "review_id": self.review_id,
            "staff_id": self.staff_id,
            "reviewer_id": self.reviewer_id,
            "review_date": self.review_date.isoformat() if self.review_date else None,
            "review_period_start": self.review_period_start.isoformat() if self.review_period_start else None,
            "review_period_end": self.review_period_end.isoformat() if self.review_period_end else None,
            "created_date": self.created_date.isoformat() if self.created_date else None,
            "last_modified": self.last_modified.isoformat() if self.last_modified else None,
            "status": self.status,
            "ratings": {
                category: {
                    "rating": rating["rating"].name,
                    "value": rating["value"],
                    "comments": rating["comments"]
                } for category, rating in self.ratings.items()
            },
            "overall_rating": self.overall_rating,
            "strengths": self.strengths,
            "areas_for_improvement": self.areas_for_improvement,
            "reviewer_comments": self.reviewer_comments,
            "staff_comments": self.staff_comments,
            "previous_goals": self.previous_goals,
            "previous_goals_achievements": self.previous_goals_achievements,
            "new_goals": [
                {
                    **goal,
                    "target_date": goal["target_date"].isoformat() if goal.get("target_date") else None
                } for goal in self.new_goals
            ],
            "development_plan": [
                {
                    **item,
                    "target_date": item["target_date"].isoformat() if item.get("target_date") else None
                } for item in self.development_plan
            ],
            "reviewer_signature": self.reviewer_signature,
            "reviewer_signature_date": self.reviewer_signature_date.isoformat() if self.reviewer_signature_date else None,
            "staff_signature": self.staff_signature,
            "staff_signature_date": self.staff_signature_date.isoformat() if self.staff_signature_date else None,
            "manager_signature": self.manager_signature,
            "manager_signature_date": self.manager_signature_date.isoformat() if self.manager_signature_date else None
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'PerformanceReview':
        """
        Create a performance review object from a dictionary.
        
        Args:
            data: Dictionary representation of a performance review
            
        Returns:
            PerformanceReview object
        """
        review = cls(
            staff_id=data["staff_id"],
            reviewer_id=data["reviewer_id"],
            review_date=date.fromisoformat(data["review_date"]) if data.get("review_date") else None,
            review_period_start=date.fromisoformat(data["review_period_start"]) if data.get("review_period_start") else None,
            review_period_end=date.fromisoformat(data["review_period_end"]) if data.get("review_period_end") else None
        )
        
        review.review_id = data["review_id"]
        review.created_date = datetime.fromisoformat(data["created_date"]) if data.get("created_date") else None
        review.last_modified = datetime.fromisoformat(data["last_modified"]) if data.get("last_modified") else None
        review.status = data.get("status", "Draft")
        
        # Convert ratings
        for category, rating_data in data.get("ratings", {}).items():
            try:
                rating = PerformanceRating[rating_data["rating"]]
                review.ratings[category] = {
                    "rating": rating,
                    "value": rating_data["value"],
                    "comments": rating_data.get("comments")
                }
            except (KeyError, ValueError):
                pass  # Skip invalid ratings
        
        review.overall_rating = data.get("overall_rating")
        review.strengths = data.get("strengths", [])
        review.areas_for_improvement = data.get("areas_for_improvement", [])
        review.reviewer_comments = data.get("reviewer_comments", "")
        review.staff_comments = data.get("staff_comments", "")
        review.previous_goals = data.get("previous_goals", [])
        review.previous_goals_achievements = data.get("previous_goals_achievements", [])
        
        # Convert new goals with dates
        review.new_goals = []
        for goal in data.get("new_goals", []):
            new_goal = dict(goal)  # Create a copy to avoid modifying the original
            if "target_date" in new_goal and new_goal["target_date"]:
                new_goal["target_date"] = date.fromisoformat(new_goal["target_date"])
            review.new_goals.append(new_goal)
        
        # Convert development plan with dates
        review.development_plan = []
        for item in data.get("development_plan", []):
            dev_item = dict(item)  # Create a copy to avoid modifying the original
            if "target_date" in dev_item and dev_item["target_date"]:
                dev_item["target_date"] = date.fromisoformat(dev_item["target_date"])
            review.development_plan.append(dev_item)
        
        review.reviewer_signature = data.get("reviewer_signature")
        review.reviewer_signature_date = datetime.fromisoformat(data["reviewer_signature_date"]) if data.get("reviewer_signature_date") else None
        review.staff_signature = data.get("staff_signature")
        review.staff_signature_date = datetime.fromisoformat(data["staff_signature_date"]) if data.get("staff_signature_date") else None
        review.manager_signature = data.get("manager_signature")
        review.manager_signature_date = datetime.fromisoformat(data["manager_signature_date"]) if data.get("manager_signature_date") else None
        
        return review