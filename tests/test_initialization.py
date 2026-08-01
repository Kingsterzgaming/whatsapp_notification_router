"""Unit tests verifying project initialization, settings, logger, and validators."""

import unittest
from pathlib import Path

from src.config.settings import Settings, get_settings
from src.utils.logger import setup_logger, get_logger
from src.utils.file_utils import ensure_directory_exists, check_file_exists
from src.validators.dataset_validator import DatasetValidator
from src.common.constants import DatasetFileName
from src.common.exceptions import DatasetNotFoundException


class TestInitialization(unittest.TestCase):
    """Test suite for Step 0 project initialization."""

    def test_settings_initialization(self):
        """Verify settings loads correctly with root directory resolution."""
        settings = get_settings()
        self.assertEqual(settings.app_name, "WhatsApp Message Notification Router")
        self.assertIsInstance(settings.dataset_dir, Path)
        self.assertIsInstance(settings.media_dir, Path)
        self.assertIsInstance(settings.output_dir, Path)
        self.assertIsInstance(settings.log_dir, Path)

    def test_logger_setup(self):
        """Verify logger setup produces a logger without errors."""
        logger = setup_logger(name="TestLogger", log_to_file=False)
        self.assertIsNotNone(logger)
        self.assertEqual(logger.name, "TestLogger")

    def test_file_utils(self):
        """Verify file and directory utility functions."""
        test_dir = Path("logs/test_tmp")
        created_dir = ensure_directory_exists(test_dir)
        self.assertTrue(created_dir.exists())

        dummy_file = test_dir / "non_existent_file.txt"
        self.assertFalse(check_file_exists(dummy_file))

        with self.assertRaises(DatasetNotFoundException):
            check_file_exists(dummy_file, raise_if_missing=True)

        # Cleanup
        if test_dir.exists():
            import shutil
            shutil.rmtree(test_dir)

    def test_dataset_validator_structure(self):
        """Verify dataset validator properly identifies missing files before dataset upload."""
        settings = get_settings()
        validator = DatasetValidator(settings.dataset_dir, settings.media_dir)
        report = validator.validate()

        self.assertIn("total_expected", report)
        self.assertEqual(report["total_expected"], len(DatasetFileName))
        self.assertIn("missing_files", report)
        self.assertIsInstance(report["missing_files"], list)


if __name__ == "__main__":
    unittest.main()
