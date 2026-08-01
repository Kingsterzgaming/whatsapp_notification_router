"""Configuration Validator verifying environment variables, paths, and directory structure."""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any, Optional

from src.config.settings import get_settings
from src.utils.logger import get_logger

logger = get_logger("ConfigValidator")


@dataclass
class ConfigValidationReport:
    """Report detailing configuration and workspace path validation."""

    is_passed: bool = True
    missing_paths: List[str] = field(default_factory=list)
    created_directories: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize report to clean dictionary."""
        return {
            "is_passed": self.is_passed,
            "missing_paths": self.missing_paths,
            "created_directories": self.created_directories,
            "warnings": self.warnings,
            "errors": self.errors,
        }


class ConfigValidator:
    """Validator verifying environment configuration and dataset/output paths."""

    def validate_and_setup(self, config_path: Optional[str] = None) -> ConfigValidationReport:
        """Validate paths, env vars, configs, and safely create missing output directories."""
        report = ConfigValidationReport()
        settings = get_settings(config_path)

        # 1. Dataset Directory Check (User dataset must exist, never modified)
        if not settings.dataset_dir.exists():
            report.errors.append(f"Dataset directory does not exist at '{settings.dataset_dir}'")
            report.missing_paths.append(str(settings.dataset_dir))

        # Check critical CSV files inside dataset
        required_csvs = ["messages.csv", "users.csv", "groups.csv", "business_accounts.csv"]
        for csv_name in required_csvs:
            csv_path = settings.dataset_dir / csv_name
            if not csv_path.exists():
                report.errors.append(f"Required dataset CSV file missing: '{csv_path}'")
                report.missing_paths.append(str(csv_path))

        # 2. Output and Log Directories Setup (Safely create if missing)
        directories_to_ensure = [
            settings.output_dir,
            settings.log_dir,
            settings.root_dir / "dataset" / "output",
            settings.root_dir / "logs",
            settings.root_dir / "configs",
            settings.root_dir / "prompts",
        ]

        for target_dir in directories_to_ensure:
            try:
                if not target_dir.exists():
                    target_dir.mkdir(parents=True, exist_ok=True)
                    report.created_directories.append(str(target_dir))
                    logger.info(f"Created missing directory: '{target_dir}'")
            except Exception as e:
                report.errors.append(f"Failed to create directory '{target_dir}': {str(e)}")

        # 3. Environment Variables Check
        gemini_key = os.getenv("GEMINI_API_KEY")
        if not gemini_key:
            report.warnings.append(
                "GEMINI_API_KEY environment variable is not set. System will operate using local heuristic fallback AI models."
            )

        report.is_passed = (len(report.errors) == 0)
        logger.info(
            f"Config Validation Complete | Passed: {report.is_passed} | "
            f"Errors: {len(report.errors)} | Warnings: {len(report.warnings)}"
        )

        return report
