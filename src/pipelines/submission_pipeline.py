"""End-to-End Submission Pipeline orchestrating Step 1 through Step 5 for competition submission."""

import time
from pathlib import Path
from typing import Dict, Any, List, Optional

from src.pipelines.base import BasePipeline
from src.cache.dataset_cache import DatasetCache
from src.context.context_builder import ContextBuilder
from src.config.settings import get_settings
from src.pipelines.multimodal_pipeline import MultimodalUnderstandingPipeline
from src.services.personalization_engine import PersonalizationEngine
from src.services.decision_engine import DecisionEngine
from src.validators.decision_validator import DecisionValidator
from src.services.output_generator import OutputGenerator
from src.validators.output_validator import OutputCSVValidator
from src.validators.config_validator import ConfigValidator
from src.validators.project_health_checker import ProjectHealthChecker
from src.services.execution_reporter import ExecutionReporter, ExecutionSummary
from src.models.decision import DecisionObject
from src.utils.logger import get_logger

logger = get_logger("SubmissionPipeline")


class SubmissionPipeline(BasePipeline):
    """Production End-to-End Submission Pipeline executing Steps 1 to 5 synchronously."""

    def __init__(self, dataset_dir: Optional[str] = None):
        self.dataset_dir = dataset_dir
        self.config_validator = ConfigValidator()
        self.multimodal_pipeline = MultimodalUnderstandingPipeline()
        self.personalization_engine = PersonalizationEngine()
        self.decision_engine = DecisionEngine()
        self.decision_validator = DecisionValidator()
        self.output_generator = OutputGenerator()
        self.output_validator = OutputCSVValidator()
        self.health_checker = ProjectHealthChecker()
        self.execution_reporter = ExecutionReporter()

        self._config: Dict[str, Any] = {}
        self._execution_stats: Dict[str, Any] = {}

    def configure(self, config: Dict[str, Any]) -> None:
        """Configure pipeline stages."""
        self._config = config or {}
        logger.info("SubmissionPipeline configured.")

    def get_status(self) -> Dict[str, Any]:
        """Return execution metrics and pipeline component health."""
        return {
            "pipeline": "SubmissionPipeline",
            "decision_engine": self.decision_engine.status(),
            "multimodal_pipeline": self.multimodal_pipeline.get_status(),
            "last_execution_stats": self._execution_stats,
        }

    def run(self) -> Dict[str, Any]:
        """Execute the complete end-to-end routing pipeline."""
        logger.info("Starting End-to-End Submission Pipeline execution...")

        # 1. Config Validation & Setup
        cfg_report = self.config_validator.validate_and_setup()
        if not cfg_report.is_passed:
            raise RuntimeError(f"Config Validation Failed: {cfg_report.errors}")

        # 2. Step 1: Load Dataset & Build Message Contexts
        ds_dir = Path(self.dataset_dir) if self.dataset_dir else get_settings().dataset_dir
        cache = DatasetCache(dataset_dir=ds_dir)
        cache.load_all()
        ctx_builder = ContextBuilder(cache=cache)
        contexts = ctx_builder.build_all_contexts()
        logger.info(f"Step 1 Complete: Built {len(contexts)} MessageContexts.")

        # Extract expected message IDs for validation
        expected_msg_ids = {msg.message_id for msg in cache.messages}

        # 3. Step 2 & 3 & 4: Process Messages sequentially
        decisions: List[DecisionObject] = []
        for idx, ctx in enumerate(contexts):
            # Step 2: Multimodal Understanding
            semantic = self.multimodal_pipeline.process_context(ctx)

            # Step 3: Personalization Reasoning
            reasoning = self.personalization_engine.process(ctx, semantic)

            # Step 4: Decision Engine & Notification Router
            decision = self.decision_engine.process(ctx, semantic, reasoning)
            decisions.append(decision)

        logger.info(f"Steps 2-4 Complete: Generated {len(decisions)} DecisionObjects.")

        # 4. Step 5 Task 1: Validate DecisionObjects
        decision_report = self.decision_validator.validate_bulk(decisions)
        if not decision_report.is_passed:
            logger.warning(f"Decision Validation Warnings/Errors: {decision_report.errors}")

        # 5. Step 5 Task 2: Output.csv Generation
        written_paths = self.output_generator.generate_csv(decisions)

        # 6. Step 5 Task 3: Validate output.csv
        primary_output_path = written_paths[0] if written_paths else "output.csv"
        csv_report = self.output_validator.validate_file(primary_output_path, expected_msg_ids)

        # 7. Step 5 Task 6 & 8: Health Check & Execution Summary
        health_report = self.health_checker.run_health_check()

        all_warnings = cfg_report.warnings + decision_report.warnings + csv_report.warnings
        all_errors = cfg_report.errors + decision_report.errors + csv_report.errors

        summary = self.execution_reporter.build_summary(
            total_messages=len(decisions),
            validation_passed=csv_report.is_passed and decision_report.is_passed,
            written_files=written_paths,
            warnings=all_warnings,
            errors=all_errors,
            metrics={
                "decision_validation": decision_report.to_dict(),
                "output_csv_validation": csv_report.to_dict(),
                "project_health": health_report.to_dict(),
            },
        )

        report_file = self.execution_reporter.save_report(summary)

        self._execution_stats = summary.to_dict()

        logger.info(
            f"End-to-End Submission Pipeline Complete | Total Processed: {len(decisions)} | "
            f"Validation Passed: {summary.validation_passed} | Duration: {summary.duration_seconds:.2f}s"
        )

        return summary.to_dict()
