import unittest
from datetime import datetime, timedelta
from src.staff_management.training import Training, TrainingStatus


class TestTraining(unittest.TestCase):
    """Test cases for the Training class."""

    def setUp(self):
        """Set up test environment before each test."""
        self.staff_id = "staff1"
        self.training_name = "Airport Security Procedures"
        self.training_type = "Security"
        self.start_date = datetime.now().date()
        self.end_date = self.start_date + timedelta(days=2)
        
        self.training = Training(
            staff_id=self.staff_id,
            training_name=self.training_name,
            training_type=self.training_type,
            start_date=self.start_date,
            end_date=self.end_date
        )

    def test_initialization(self):
        """Test training initialization."""
        self.assertEqual(self.training.staff_id, self.staff_id)
        self.assertEqual(self.training.training_name, self.training_name)
        self.assertEqual(self.training.training_type, self.training_type)
        self.assertEqual(self.training.start_date, self.start_date)
        self.assertEqual(self.training.end_date, self.end_date)
        self.assertEqual(self.training.status, TrainingStatus.SCHEDULED)
        self.assertIsNone(self.training.provider)
        self.assertIsNone(self.training.location)
        self.assertIsNone(self.training.instructor)
        self.assertIsNone(self.training.cost)
        self.assertIsNone(self.training.duration_hours)
        self.assertFalse(self.training.mandatory)
        self.assertIsNone(self.training.certification_id)
        self.assertIsNone(self.training.certification_expiry)
        self.assertIsNone(self.training.completion_date)
        self.assertIsNone(self.training.completion_score)
        self.assertIsNone(self.training.pass_fail)
        self.assertIsNone(self.training.certificate_url)
        self.assertIsNone(self.training.feedback)
        self.assertEqual(len(self.training.prerequisites), 0)
        self.assertEqual(len(self.training.materials), 0)
        self.assertEqual(len(self.training.notes), 0)
        self.assertEqual(len(self.training.attachments), 0)
        self.assertIsNotNone(self.training.training_id)  # Should generate a UUID

    def test_update_status(self):
        """Test updating training status."""
        self.assertEqual(self.training.status, TrainingStatus.SCHEDULED)
        
        # Update status to in progress
        self.training.update_status(TrainingStatus.IN_PROGRESS)
        self.assertEqual(self.training.status, TrainingStatus.IN_PROGRESS)
        
        # Check that status history is updated
        self.assertEqual(len(self.training.status_history), 2)  # Initial + update
        self.assertEqual(self.training.status_history[0]["status"], TrainingStatus.SCHEDULED)
        self.assertEqual(self.training.status_history[1]["status"], TrainingStatus.IN_PROGRESS)
        
        # Update status to completed
        self.training.update_status(TrainingStatus.COMPLETED, "Completed with distinction")
        self.assertEqual(self.training.status, TrainingStatus.COMPLETED)
        
        # Check that status history is updated again
        self.assertEqual(len(self.training.status_history), 3)  # Initial + 2 updates
        self.assertEqual(self.training.status_history[2]["status"], TrainingStatus.COMPLETED)
        self.assertEqual(self.training.status_history[2]["comment"], "Completed with distinction")

    def test_set_training_details(self):
        """Test setting training details."""
        # Set training details
        self.training.set_training_details(
            provider="Airport Security Training Inc.",
            location="Terminal 1 Training Room",
            instructor="John Smith",
            cost=500.00,
            duration_hours=16,
            mandatory=True
        )
        
        self.assertEqual(self.training.provider, "Airport Security Training Inc.")
        self.assertEqual(self.training.location, "Terminal 1 Training Room")
        self.assertEqual(self.training.instructor, "John Smith")
        self.assertEqual(self.training.cost, 500.00)
        self.assertEqual(self.training.duration_hours, 16)
        self.assertTrue(self.training.mandatory)

    def test_set_certification_details(self):
        """Test setting certification details."""
        # Set certification details
        expiry_date = datetime.now().date() + timedelta(days=365)  # 1 year from now
        self.training.set_certification_details("SEC-12345", expiry_date)
        
        self.assertEqual(self.training.certification_id, "SEC-12345")
        self.assertEqual(self.training.certification_expiry, expiry_date)

    def test_complete_training(self):
        """Test completing training."""
        # Complete training
        completion_date = datetime.now().date()
        self.training.complete_training(
            completion_date=completion_date,
            score=92,
            pass_fail=True,
            certificate_url="https://example.com/certificates/12345",
            feedback="Excellent understanding of security procedures"
        )
        
        self.assertEqual(self.training.completion_date, completion_date)
        self.assertEqual(self.training.completion_score, 92)
        self.assertTrue(self.training.pass_fail)
        self.assertEqual(self.training.certificate_url, "https://example.com/certificates/12345")
        self.assertEqual(self.training.feedback, "Excellent understanding of security procedures")
        self.assertEqual(self.training.status, TrainingStatus.COMPLETED)  # Status should be updated

    def test_add_prerequisite(self):
        """Test adding prerequisites to training."""
        # Add prerequisites
        self.training.add_prerequisite("Basic Security Awareness")
        self.training.add_prerequisite("First Aid Training")
        
        self.assertEqual(len(self.training.prerequisites), 2)
        self.assertEqual(self.training.prerequisites[0], "Basic Security Awareness")
        self.assertEqual(self.training.prerequisites[1], "First Aid Training")

    def test_add_material(self):
        """Test adding materials to training."""
        # Add materials
        self.training.add_material("Security Manual", "https://example.com/materials/security-manual")
        self.training.add_material("Training Slides", "https://example.com/materials/slides")
        
        self.assertEqual(len(self.training.materials), 2)
        self.assertEqual(self.training.materials[0]["name"], "Security Manual")
        self.assertEqual(self.training.materials[0]["url"], "https://example.com/materials/security-manual")
        self.assertEqual(self.training.materials[1]["name"], "Training Slides")
        self.assertEqual(self.training.materials[1]["url"], "https://example.com/materials/slides")

    def test_add_note(self):
        """Test adding notes to training."""
        # Add notes
        self.training.add_note("Participant should bring ID card")
        self.training.add_note("Lunch will be provided")
        
        self.assertEqual(len(self.training.notes), 2)
        self.assertEqual(self.training.notes[0]["text"], "Participant should bring ID card")
        self.assertEqual(self.training.notes[1]["text"], "Lunch will be provided")
        
        # Check that notes contain timestamps
        for note in self.training.notes:
            self.assertIn("timestamp", note)

    def test_add_attachment(self):
        """Test adding attachments to training."""
        # Add attachments
        self.training.add_attachment("registration_form.pdf", "path/to/registration_form.pdf")
        self.training.add_attachment("course_outline.pdf", "path/to/course_outline.pdf")
        
        self.assertEqual(len(self.training.attachments), 2)
        self.assertEqual(self.training.attachments[0]["name"], "registration_form.pdf")
        self.assertEqual(self.training.attachments[0]["path"], "path/to/registration_form.pdf")
        self.assertEqual(self.training.attachments[1]["name"], "course_outline.pdf")
        self.assertEqual(self.training.attachments[1]["path"], "path/to/course_outline.pdf")

    def test_is_expired(self):
        """Test checking if certification is expired."""
        # No expiry date set initially
        self.assertFalse(self.training.is_expired())
        
        # Set certification with future expiry date
        future_date = datetime.now().date() + timedelta(days=30)  # 30 days from now
        self.training.set_certification_details("SEC-12345", future_date)
        self.assertFalse(self.training.is_expired())  # Not expired yet
        
        # Set certification with past expiry date
        past_date = datetime.now().date() - timedelta(days=1)  # Yesterday
        self.training.set_certification_details("SEC-12345", past_date)
        self.assertTrue(self.training.is_expired())  # Now expired

    def test_days_until_expiry(self):
        """Test calculating days until certification expiry."""
        # No expiry date set initially
        self.assertIsNone(self.training.days_until_expiry())
        
        # Set certification with future expiry date
        future_date = datetime.now().date() + timedelta(days=30)  # 30 days from now
        self.training.set_certification_details("SEC-12345", future_date)
        self.assertEqual(self.training.days_until_expiry(), 30)
        
        # Set certification with past expiry date
        past_date = datetime.now().date() - timedelta(days=5)  # 5 days ago
        self.training.set_certification_details("SEC-12345", past_date)
        self.assertEqual(self.training.days_until_expiry(), -5)  # Negative days (expired)

    def test_is_due_for_renewal(self):
        """Test checking if certification is due for renewal."""
        # No expiry date set initially
        self.assertFalse(self.training.is_due_for_renewal())
        
        # Set certification with expiry date far in future
        far_future_date = datetime.now().date() + timedelta(days=100)  # 100 days from now
        self.training.set_certification_details("SEC-12345", far_future_date)
        self.assertFalse(self.training.is_due_for_renewal())  # Not due for renewal yet
        
        # Set certification with expiry date approaching (29 days from now)
        approaching_date = datetime.now().date() + timedelta(days=29)
        self.training.set_certification_details("SEC-12345", approaching_date)
        self.assertTrue(self.training.is_due_for_renewal())  # Due for renewal (within 30 days)
        
        # Set certification with past expiry date
        past_date = datetime.now().date() - timedelta(days=1)  # Yesterday
        self.training.set_certification_details("SEC-12345", past_date)
        self.assertTrue(self.training.is_due_for_renewal())  # Due for renewal (expired)

    def test_to_dict(self):
        """Test converting training to dictionary."""
        # Add some data to the training
        self.training.set_training_details(
            provider="Airport Security Training Inc.",
            location="Terminal 1 Training Room",
            instructor="John Smith",
            cost=500.00,
            duration_hours=16,
            mandatory=True
        )
        expiry_date = datetime.now().date() + timedelta(days=365)  # 1 year from now
        self.training.set_certification_details("SEC-12345", expiry_date)
        self.training.add_prerequisite("Basic Security Awareness")
        self.training.add_material("Security Manual", "https://example.com/materials/security-manual")
        self.training.add_note("Participant should bring ID card")
        self.training.add_attachment("registration_form.pdf", "path/to/registration_form.pdf")
        self.training.update_status(TrainingStatus.COMPLETED)
        
        # Convert to dictionary
        training_dict = self.training.to_dict()
        
        # Check dictionary contents
        self.assertEqual(training_dict["staff_id"], self.staff_id)
        self.assertEqual(training_dict["training_name"], self.training_name)
        self.assertEqual(training_dict["training_type"], self.training_type)
        self.assertEqual(training_dict["status"], TrainingStatus.COMPLETED.name)
        self.assertEqual(training_dict["provider"], "Airport Security Training Inc.")
        self.assertEqual(training_dict["location"], "Terminal 1 Training Room")
        self.assertEqual(training_dict["instructor"], "John Smith")
        self.assertEqual(training_dict["cost"], 500.00)
        self.assertEqual(training_dict["duration_hours"], 16)
        self.assertTrue(training_dict["mandatory"])
        self.assertEqual(training_dict["certification_id"], "SEC-12345")
        self.assertEqual(len(training_dict["prerequisites"]), 1)
        self.assertEqual(len(training_dict["materials"]), 1)
        self.assertEqual(len(training_dict["notes"]), 1)
        self.assertEqual(len(training_dict["attachments"]), 1)

    def test_from_dict(self):
        """Test creating training from dictionary."""
        # Create a training dictionary
        training_dict = {
            "training_id": "12345678-1234-5678-1234-567812345678",
            "staff_id": "staff2",
            "training_name": "Advanced Security Screening",
            "training_type": "Security",
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "status": "COMPLETED",
            "status_history": [
                {"status": "SCHEDULED", "timestamp": datetime.now().isoformat()},
                {"status": "IN_PROGRESS", "timestamp": datetime.now().isoformat()},
                {"status": "COMPLETED", "timestamp": datetime.now().isoformat(), "comment": "Completed successfully"}
            ],
            "provider": "Security Training Corp",
            "location": "Terminal 2 Conference Room",
            "instructor": "Jane Doe",
            "cost": 750.00,
            "duration_hours": 24,
            "mandatory": True,
            "certification_id": "ADV-SEC-789",
            "certification_expiry": (datetime.now().date() + timedelta(days=730)).isoformat(),  # 2 years
            "completion_date": datetime.now().date().isoformat(),
            "completion_score": 95,
            "pass_fail": True,
            "certificate_url": "https://example.com/certificates/789",
            "feedback": "Excellent performance",
            "prerequisites": ["Basic Security Screening", "Customer Service Training"],
            "materials": [
                {"name": "Training Manual", "url": "https://example.com/materials/manual"}
            ],
            "notes": [
                {"text": "Bring security badge", "timestamp": datetime.now().isoformat()}
            ],
            "attachments": [
                {"name": "schedule.pdf", "path": "path/to/schedule.pdf"}
            ]
        }
        
        # Create training from dictionary
        training = Training.from_dict(training_dict)
        
        # Check training attributes
        self.assertEqual(training.training_id, "12345678-1234-5678-1234-567812345678")
        self.assertEqual(training.staff_id, "staff2")
        self.assertEqual(training.training_name, "Advanced Security Screening")
        self.assertEqual(training.training_type, "Security")
        self.assertEqual(training.start_date, self.start_date)
        self.assertEqual(training.end_date, self.end_date)
        self.assertEqual(training.status, TrainingStatus.COMPLETED)
        self.assertEqual(len(training.status_history), 3)
        self.assertEqual(training.status_history[2]["comment"], "Completed successfully")
        self.assertEqual(training.provider, "Security Training Corp")
        self.assertEqual(training.location, "Terminal 2 Conference Room")
        self.assertEqual(training.instructor, "Jane Doe")
        self.assertEqual(training.cost, 750.00)
        self.assertEqual(training.duration_hours, 24)
        self.assertTrue(training.mandatory)
        self.assertEqual(training.certification_id, "ADV-SEC-789")
        self.assertEqual(training.completion_score, 95)
        self.assertTrue(training.pass_fail)
        self.assertEqual(training.certificate_url, "https://example.com/certificates/789")
        self.assertEqual(training.feedback, "Excellent performance")
        self.assertEqual(len(training.prerequisites), 2)
        self.assertEqual(training.prerequisites[0], "Basic Security Screening")
        self.assertEqual(len(training.materials), 1)
        self.assertEqual(training.materials[0]["name"], "Training Manual")
        self.assertEqual(len(training.notes), 1)
        self.assertEqual(training.notes[0]["text"], "Bring security badge")
        self.assertEqual(len(training.attachments), 1)
        self.assertEqual(training.attachments[0]["name"], "schedule.pdf")


if __name__ == "__main__":
    unittest.main()