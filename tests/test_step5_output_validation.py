"""Unit tests for Step 5 Output Generation, Validation, and Submission Pipeline."""

import unittest
import os
import csv
from pathlib import Path

from src.models.decision import DecisionObject, DecisionTrace
from src.validators.decision_validator import DecisionValidator
from src.validators.output_validator import OutputCSVValidator
from src.validators.config_validator import ConfigValidator
from src.validators.project_health_checker import ProjectHealthChecker
from src.services.output_generator import OutputGenerator
from src.pipelines.submission_pipeline import SubmissionPipeline


class TestStep5OutputValidation(unittest.TestCase):
    """Test suite verifying Step 5 output generation and validation modules."""

    def setUp(self):
        """Build test decision objects."""
        self.valid_decision = DecisionObject(
            message_id="msg_test_100",
            action="notify",
            message_type="urgent",
            reason="High semantic urgency and priority score.",
            confidence=0.92,
            evidence_message_ids="msg_past_001;msg_past_002",
            priority_score=0.85,
            risk_score=0.05,
            importance_score=0.90,
        )

        self.invalid_decision = DecisionObject(
            message_id="msg_test_101",
            action="invalid_action",
            message_type="unknown_type",
            reason="",
            confidence=1.5,  # Out of range
            evidence_message_ids="",
            priority_score=0.2,
            risk_score=0.1,
            importance_score=0.2,
        )

    def test_decision_validator_single(self):
        """Verify DecisionValidator detects schema flaws in individual decision objects."""
        validator = DecisionValidator()

        errs_valid = validator.validate_single(self.valid_decision)
        self.assertEqual(len(errs_valid), 0)

        errs_invalid = validator.validate_single(self.invalid_decision)
        self.assertGreater(len(errs_invalid), 0)

    def test_decision_validator_bulk(self):
        """Verify DecisionValidator bulk validation metrics."""
        validator = DecisionValidator()
        report = validator.validate_bulk([self.valid_decision])
        self.assertTrue(report.is_passed)
        self.assertEqual(report.total_valid, 1)

    def test_output_generator_and_validator(self):
        """Verify OutputGenerator writes output.csv and OutputCSVValidator verifies it."""
        generator = OutputGenerator()
        generator.initialize()

        test_out_path = Path("logs/test_output.csv")
        written = generator.generate_csv([self.valid_decision], target_path=str(test_out_path))

        self.assertTrue(test_out_path.exists())

        validator = OutputCSVValidator()
        report = validator.validate_file(
            output_csv_path=str(test_out_path),
            expected_message_ids={"msg_test_100"},
        )
        self.assertTrue(report.is_passed)
        self.assertEqual(report.row_count, 1)

        # Cleanup
        if test_out_path.exists():
            test_out_path.unlink()

    def test_config_validator(self):
        """Verify ConfigValidator verifies directory structure."""
        validator = ConfigValidator()
        report = validator.validate_and_setup()
        self.assertTrue(report.is_passed)

    def test_project_health_checker(self):
        """Verify ProjectHealthChecker validates Python syntax and structure."""
        checker = ProjectHealthChecker()
        report = checker.run_health_check()
        self.assertTrue(report.is_healthy)
        self.assertTrue(report.quality_checks.get("ast_syntax_clean"))


if __name__ == "__main__":
    unittest.main()
