import unittest
from datetime import datetime, timedelta
from src.staff_management.performance_review import PerformanceReview, PerformanceRating


class TestPerformanceReview(unittest.TestCase):
    """Test cases for the PerformanceReview class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.staff_id = "staff1"
        self.reviewer_id = "manager1"
        self.review_date = datetime.now().date()
        self.review_period_start = self.review_date - timedelta(days=365)  # 1 year ago
        self.review_period_end = self.review_date
        
        self.review = PerformanceReview(
            staff_id=self.staff_id,
            reviewer_id=self.reviewer_id,
            review_date=self.review_date,
            review_period_start=self.review_period_start,
            review_period_end=self.review_period_end
        )

    def test_initialization(self):
        """Test performance review initialization."""
        self.assertEqual(self.review.staff_id, self.staff_id)
        self.assertEqual(self.review.reviewer_id, self.reviewer_id)
        self.assertEqual(self.review.review_date, self.review_date)
        self.assertEqual(self.review.review_period_start, self.review_period_start)
        self.assertEqual(self.review.review_period_end, self.review_period_end)
        self.assertEqual(self.review.status, "draft")
        self.assertEqual(len(self.review.ratings), 0)
        self.assertIsNone(self.review.overall_rating)
        self.assertEqual(len(self.review.strengths), 0)
        self.assertEqual(len(self.review.areas_for_improvement), 0)
        self.assertIsNone(self.review.reviewer_comments)
        self.assertIsNone(self.review.staff_comments)
        self.assertEqual(len(self.review.previous_goals), 0)
        self.assertEqual(len(self.review.new_goals), 0)
        self.assertIsNone(self.review.development_plan)
        self.assertFalse(self.review.reviewer_signed)
        self.assertIsNone(self.review.reviewer_signed_date)
        self.assertFalse(self.review.staff_signed)
        self.assertIsNone(self.review.staff_signed_date)
        self.assertIsNotNone(self.review.review_id)  # Should generate a UUID

    def test_add_rating(self):
        """Test adding ratings to performance review."""
        # Add ratings for different categories
        self.review.add_rating("Job Knowledge", PerformanceRating.EXCEEDS_EXPECTATIONS)
        self.review.add_rating("Communication", PerformanceRating.MEETS_EXPECTATIONS)
        self.review.add_rating("Teamwork", PerformanceRating.NEEDS_IMPROVEMENT)
        self.review.add_rating("Reliability", PerformanceRating.EXCEEDS_EXPECTATIONS)
        
        self.assertEqual(len(self.review.ratings), 4)
        self.assertEqual(self.review.ratings["Job Knowledge"], PerformanceRating.EXCEEDS_EXPECTATIONS)
        self.assertEqual(self.review.ratings["Communication"], PerformanceRating.MEETS_EXPECTATIONS)
        self.assertEqual(self.review.ratings["Teamwork"], PerformanceRating.NEEDS_IMPROVEMENT)
        self.assertEqual(self.review.ratings["Reliability"], PerformanceRating.EXCEEDS_EXPECTATIONS)

    def test_calculate_overall_rating(self):
        """Test calculating overall rating."""
        # Initially no overall rating
        self.assertIsNone(self.review.overall_rating)
        
        # Add ratings
        self.review.add_rating("Job Knowledge", PerformanceRating.EXCEEDS_EXPECTATIONS)  # 4
        self.review.add_rating("Communication", PerformanceRating.MEETS_EXPECTATIONS)  # 3
        self.review.add_rating("Teamwork", PerformanceRating.NEEDS_IMPROVEMENT)  # 2
        self.review.add_rating("Reliability", PerformanceRating.EXCEEDS_EXPECTATIONS)  # 4
        
        # Calculate overall rating
        self.review.calculate_overall_rating()
        
        # Overall rating should be average (4 + 3 + 2 + 4) / 4 = 3.25 -> MEETS_EXPECTATIONS
        self.assertEqual(self.review.overall_rating, PerformanceRating.MEETS_EXPECTATIONS)
        
        # Add another rating that changes the average
        self.review.add_rating("Initiative", PerformanceRating.OUTSTANDING)  # 5
        
        # Recalculate overall rating
        self.review.calculate_overall_rating()
        
        # New overall rating should be (4 + 3 + 2 + 4 + 5) / 5 = 3.6 -> EXCEEDS_EXPECTATIONS
        self.assertEqual(self.review.overall_rating, PerformanceRating.EXCEEDS_EXPECTATIONS)

    def test_add_strength(self):
        """Test adding strengths to performance review."""
        # Add strengths
        self.review.add_strength("Excellent problem-solving skills")
        self.review.add_strength("Strong technical knowledge")
        self.review.add_strength("Great team player")
        
        self.assertEqual(len(self.review.strengths), 3)
        self.assertEqual(self.review.strengths[0], "Excellent problem-solving skills")
        self.assertEqual(self.review.strengths[1], "Strong technical knowledge")
        self.assertEqual(self.review.strengths[2], "Great team player")

    def test_add_area_for_improvement(self):
        """Test adding areas for improvement to performance review."""
        # Add areas for improvement
        self.review.add_area_for_improvement("Time management skills")
        self.review.add_area_for_improvement("Documentation practices")
        
        self.assertEqual(len(self.review.areas_for_improvement), 2)
        self.assertEqual(self.review.areas_for_improvement[0], "Time management skills")
        self.assertEqual(self.review.areas_for_improvement[1], "Documentation practices")

    def test_set_reviewer_comments(self):
        """Test setting reviewer comments."""
        # Set reviewer comments
        comments = "Overall, the employee has shown great progress this year. "
        comments += "Their technical skills have improved significantly."
        self.review.set_reviewer_comments(comments)
        
        self.assertEqual(self.review.reviewer_comments, comments)

    def test_set_staff_comments(self):
        """Test setting staff comments."""
        # Set staff comments
        comments = "I appreciate the feedback and will work on the areas for improvement. "
        comments += "I would like more training opportunities in the coming year."
        self.review.set_staff_comments(comments)
        
        self.assertEqual(self.review.staff_comments, comments)

    def test_add_previous_goal(self):
        """Test adding previous goals to performance review."""
        # Add previous goals
        self.review.add_previous_goal("Complete security certification", "Completed")
        self.review.add_previous_goal("Improve customer service skills", "Partially completed")
        self.review.add_previous_goal("Learn new scheduling system", "Not started")
        
        self.assertEqual(len(self.review.previous_goals), 3)
        self.assertEqual(self.review.previous_goals[0]["goal"], "Complete security certification")
        self.assertEqual(self.review.previous_goals[0]["status"], "Completed")
        self.assertEqual(self.review.previous_goals[1]["goal"], "Improve customer service skills")
        self.assertEqual(self.review.previous_goals[1]["status"], "Partially completed")
        self.assertEqual(self.review.previous_goals[2]["goal"], "Learn new scheduling system")
        self.assertEqual(self.review.previous_goals[2]["status"], "Not started")

    def test_add_new_goal(self):
        """Test adding new goals to performance review."""
        # Add new goals
        self.review.add_new_goal("Obtain advanced security certification", "December 2023")
        self.review.add_new_goal("Mentor junior staff members", "Ongoing")
        
        self.assertEqual(len(self.review.new_goals), 2)
        self.assertEqual(self.review.new_goals[0]["goal"], "Obtain advanced security certification")
        self.assertEqual(self.review.new_goals[0]["target_date"], "December 2023")
        self.assertEqual(self.review.new_goals[1]["goal"], "Mentor junior staff members")
        self.assertEqual(self.review.new_goals[1]["target_date"], "Ongoing")

    def test_set_development_plan(self):
        """Test setting development plan."""
        # Set development plan
        plan = "1. Attend advanced security training course\n"
        plan += "2. Shadow senior staff for two weeks\n"
        plan += "3. Complete online customer service course"
        self.review.set_development_plan(plan)
        
        self.assertEqual(self.review.development_plan, plan)

    def test_update_status(self):
        """Test updating review status."""
        # Initial status
        self.assertEqual(self.review.status, "draft")
        
        # Update status
        self.review.update_status("in_review")
        self.assertEqual(self.review.status, "in_review")
        
        # Update status again
        self.review.update_status("completed")
        self.assertEqual(self.review.status, "completed")

    def test_sign_review(self):
        """Test signing the review."""
        # Initially not signed
        self.assertFalse(self.review.reviewer_signed)
        self.assertIsNone(self.review.reviewer_signed_date)
        self.assertFalse(self.review.staff_signed)
        self.assertIsNone(self.review.staff_signed_date)
        
        # Reviewer signs
        self.review.sign_review("reviewer", self.reviewer_id)
        self.assertTrue(self.review.reviewer_signed)
        self.assertIsNotNone(self.review.reviewer_signed_date)
        self.assertFalse(self.review.staff_signed)  # Still not signed by staff
        
        # Staff signs
        self.review.sign_review("staff", self.staff_id)
        self.assertTrue(self.review.reviewer_signed)
        self.assertTrue(self.review.staff_signed)
        self.assertIsNotNone(self.review.staff_signed_date)
        
        # Try to sign with wrong ID
        with self.assertRaises(ValueError):
            self.review.sign_review("reviewer", "wrong_id")
        
        with self.assertRaises(ValueError):
            self.review.sign_review("staff", "wrong_id")

    def test_is_complete(self):
        """Test checking if review is complete."""
        # Initially incomplete
        self.assertFalse(self.review.is_complete())
        
        # Add required elements
        self.review.add_rating("Job Knowledge", PerformanceRating.MEETS_EXPECTATIONS)
        self.review.calculate_overall_rating()
        self.review.add_strength("Good communication")
        self.review.add_area_for_improvement("Time management")
        self.review.set_reviewer_comments("Good performance overall")
        self.review.add_new_goal("Improve time management", "Next quarter")
        self.review.set_development_plan("Attend time management workshop")
        
        # Still incomplete (not signed)
        self.assertFalse(self.review.is_complete())
        
        # Sign review
        self.review.sign_review("reviewer", self.reviewer_id)
        self.review.sign_review("staff", self.staff_id)
        
        # Now complete
        self.assertTrue(self.review.is_complete())

    def test_to_dict(self):
        """Test converting performance review to dictionary."""
        # Add data to the review
        self.review.add_rating("Job Knowledge", PerformanceRating.EXCEEDS_EXPECTATIONS)
        self.review.add_rating("Communication", PerformanceRating.MEETS_EXPECTATIONS)
        self.review.calculate_overall_rating()
        self.review.add_strength("Excellent problem-solving skills")
        self.review.add_area_for_improvement("Time management skills")
        self.review.set_reviewer_comments("Great progress this year")
        self.review.set_staff_comments("Thank you for the feedback")
        self.review.add_previous_goal("Complete security certification", "Completed")
        self.review.add_new_goal("Obtain advanced security certification", "December 2023")
        self.review.set_development_plan("Attend advanced security training course")
        self.review.update_status("in_review")
        self.review.sign_review("reviewer", self.reviewer_id)
        
        # Convert to dictionary
        review_dict = self.review.to_dict()
        
        # Check dictionary contents
        self.assertEqual(review_dict["staff_id"], self.staff_id)
        self.assertEqual(review_dict["reviewer_id"], self.reviewer_id)
        self.assertEqual(review_dict["status"], "in_review")
        self.assertEqual(len(review_dict["ratings"]), 2)
        self.assertEqual(review_dict["overall_rating"], PerformanceRating.MEETS_EXPECTATIONS.name)
        self.assertEqual(len(review_dict["strengths"]), 1)
        self.assertEqual(len(review_dict["areas_for_improvement"]), 1)
        self.assertEqual(review_dict["reviewer_comments"], "Great progress this year")
        self.assertEqual(review_dict["staff_comments"], "Thank you for the feedback")
        self.assertEqual(len(review_dict["previous_goals"]), 1)
        self.assertEqual(len(review_dict["new_goals"]), 1)
        self.assertEqual(review_dict["development_plan"], "Attend advanced security training course")
        self.assertTrue(review_dict["reviewer_signed"])
        self.assertIsNotNone(review_dict["reviewer_signed_date"])
        self.assertFalse(review_dict["staff_signed"])

    def test_from_dict(self):
        """Test creating performance review from dictionary."""
        # Create a review dictionary
        review_dict = {
            "review_id": "12345678-1234-5678-1234-567812345678",
            "staff_id": "staff2",
            "reviewer_id": "manager2",
            "review_date": self.review_date.isoformat(),
            "review_period_start": self.review_period_start.isoformat(),
            "review_period_end": self.review_period_end.isoformat(),
            "status": "completed",
            "ratings": {
                "Job Knowledge": "OUTSTANDING",
                "Communication": "EXCEEDS_EXPECTATIONS",
                "Teamwork": "MEETS_EXPECTATIONS"
            },
            "overall_rating": "EXCEEDS_EXPECTATIONS",
            "strengths": ["Technical expertise", "Leadership skills"],
            "areas_for_improvement": ["Documentation"],
            "reviewer_comments": "Outstanding performance this year",
            "staff_comments": "I appreciate the recognition",
            "previous_goals": [
                {"goal": "Lead project team", "status": "Completed"}
            ],
            "new_goals": [
                {"goal": "Mentor junior staff", "target_date": "Q3 2023"}
            ],
            "development_plan": "Attend leadership workshop",
            "reviewer_signed": True,
            "reviewer_signed_date": datetime.now().isoformat(),
            "staff_signed": True,
            "staff_signed_date": datetime.now().isoformat()
        }
        
        # Create review from dictionary
        review = PerformanceReview.from_dict(review_dict)
        
        # Check review attributes
        self.assertEqual(review.review_id, "12345678-1234-5678-1234-567812345678")
        self.assertEqual(review.staff_id, "staff2")
        self.assertEqual(review.reviewer_id, "manager2")
        self.assertEqual(review.review_date, self.review_date)
        self.assertEqual(review.review_period_start, self.review_period_start)
        self.assertEqual(review.review_period_end, self.review_period_end)
        self.assertEqual(review.status, "completed")
        self.assertEqual(len(review.ratings), 3)
        self.assertEqual(review.ratings["Job Knowledge"], PerformanceRating.OUTSTANDING)
        self.assertEqual(review.overall_rating, PerformanceRating.EXCEEDS_EXPECTATIONS)
        self.assertEqual(len(review.strengths), 2)
        self.assertEqual(review.strengths[0], "Technical expertise")
        self.assertEqual(len(review.areas_for_improvement), 1)
        self.assertEqual(review.areas_for_improvement[0], "Documentation")
        self.assertEqual(review.reviewer_comments, "Outstanding performance this year")
        self.assertEqual(review.staff_comments, "I appreciate the recognition")
        self.assertEqual(len(review.previous_goals), 1)
        self.assertEqual(review.previous_goals[0]["goal"], "Lead project team")
        self.assertEqual(len(review.new_goals), 1)
        self.assertEqual(review.new_goals[0]["goal"], "Mentor junior staff")
        self.assertEqual(review.development_plan, "Attend leadership workshop")
        self.assertTrue(review.reviewer_signed)
        self.assertTrue(review.staff_signed)


if __name__ == "__main__":
    unittest.main()