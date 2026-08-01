"""Execution Reporter generating audit logs, timing metrics, and execution reports."""

import json
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

from src.config.settings import get_settings
from src.utils.logger import get_logger

logger = get_logger("ExecutionReporter")


@dataclass
class ExecutionSummary:
    """Dataclass holding pipeline run metadata and metrics."""

    run_id: str
    start_time: str
    end_time: str
    duration_seconds: float
    total_messages_processed: int
    validation_passed: bool
    written_files: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize summary to clean dictionary."""
        return {
            "run_id": self.run_id,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": round(self.duration_seconds, 2),
            "total_messages_processed": self.total_messages_processed,
            "validation_passed": self.validation_passed,
            "written_files": self.written_files,
            "warnings": self.warnings,
            "errors": self.errors,
            "metrics": self.metrics,
        }


class ExecutionReporter:
    """Service logging pipeline execution metrics and writing structured summary reports."""

    def __init__(self):
        self.start_timestamp = time.time()
        self.start_iso = datetime.now().isoformat()
        self.run_id = f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

    def build_summary(
        self,
        total_messages: int,
        validation_passed: bool,
        written_files: List[str],
        warnings: Optional[List[str]] = None,
        errors: Optional[List[str]] = None,
        metrics: Optional[Dict[str, Any]] = None,
    ) -> ExecutionSummary:
        """Construct ExecutionSummary object."""
        end_time = time.time()
        end_iso = datetime.now().isoformat()
        duration = end_time - self.start_timestamp

        return ExecutionSummary(
            run_id=self.run_id,
            start_time=self.start_iso,
            end_time=end_iso,
            duration_seconds=duration,
            total_messages_processed=total_messages,
            validation_passed=validation_passed,
            written_files=written_files,
            warnings=warnings or [],
            errors=errors or [],
            metrics=metrics or {},
        )

    def save_report(
        self,
        summary: ExecutionSummary,
        report_dir: Optional[str] = None,
    ) -> str:
        """Save execution summary to logs/execution_report.json."""
        settings = get_settings()
        out_dir = Path(report_dir) if report_dir else settings.log_dir
        out_dir.mkdir(parents=True, exist_ok=True)

        report_file = out_dir / "execution_report.json"
        try:
            with open(report_file, "w", encoding="utf-8") as f:
                json.dump(summary.to_dict(), f, indent=2)
            logger.info(f"Saved execution report to '{report_file.resolve()}'")
            return str(report_file.resolve())
        except Exception as e:
            logger.error(f"Failed to save execution report: {str(e)}")
            return ""
