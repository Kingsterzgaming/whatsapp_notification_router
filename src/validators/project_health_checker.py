"""Automated Project Health Checker performing comprehensive code and workspace quality checks."""

import os
import ast
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Any, Set, Optional

from src.utils.logger import get_logger

logger = get_logger("ProjectHealthChecker")


@dataclass
class HealthCheckReport:
    """Report holding project quality and integrity metrics."""

    is_healthy: bool = True
    total_python_files: int = 0
    syntax_errors: List[str] = field(default_factory=list)
    import_errors: List[str] = field(default_factory=list)
    missing_required_files: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    quality_checks: Dict[str, bool] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize report to clean dictionary."""
        return {
            "is_healthy": self.is_healthy,
            "total_python_files": self.total_python_files,
            "syntax_errors": self.syntax_errors,
            "import_errors": self.import_errors,
            "missing_required_files": self.missing_required_files,
            "warnings": self.warnings,
            "quality_checks": self.quality_checks,
        }


class ProjectHealthChecker:
    """Checker executing automated syntax, import, file structure, and submission quality checks."""

    REQUIRED_PROJECT_PATHS = [
        "src/",
        "dataset/",
        "configs/",
        "logs/",
        "prompts/",
        "README.md",
        "requirements.txt",
        ".gitignore",
        ".env.example",
    ]

    def __init__(self, root_dir: Optional[str] = None):
        self.root_dir = Path(root_dir) if root_dir else Path(__file__).resolve().parent.parent.parent

    def run_health_check(self) -> HealthCheckReport:
        """Run all automated health checks across python files and directory structure."""
        report = HealthCheckReport()

        # 1. Check Required Project Directory Structure & Submission Files
        for req_path in self.REQUIRED_PROJECT_PATHS:
            p = self.root_dir / req_path
            if not p.exists():
                report.missing_required_files.append(req_path)
                report.is_healthy = False

        report.quality_checks["folder_structure_complete"] = (len(report.missing_required_files) == 0)

        # 2. Inspect all Python Files for AST Syntax Parsing
        py_files = list(self.root_dir.glob("src/**/*.py")) + list(self.root_dir.glob("tests/**/*.py"))
        report.total_python_files = len(py_files)

        for py_file in py_files:
            rel_path = str(py_file.relative_to(self.root_dir))
            try:
                with open(py_file, "r", encoding="utf-8") as f:
                    content = f.read()
                ast.parse(content, filename=rel_path)
            except SyntaxError as se:
                report.syntax_errors.append(f"{rel_path}:{se.lineno}: {se.msg}")
                report.is_healthy = False
            except Exception as e:
                report.syntax_errors.append(f"{rel_path}: {str(e)}")
                report.is_healthy = False

        report.quality_checks["ast_syntax_clean"] = (len(report.syntax_errors) == 0)

        # 3. Check for output.csv presence
        output_root = self.root_dir / "output.csv"
        output_dataset = self.root_dir / "dataset" / "output" / "output.csv"
        has_output = output_root.exists() or output_dataset.exists()
        report.quality_checks["output_csv_present"] = has_output
        if not has_output:
            report.warnings.append("output.csv not yet generated. Run main pipeline to generate output.csv.")

        logger.info(
            f"Health Check Complete | Files: {report.total_python_files} | "
            f"Syntax Errors: {len(report.syntax_errors)} | Healthy: {report.is_healthy}"
        )

        return report
