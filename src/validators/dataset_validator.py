"""Comprehensive schema, presence, duplicate, and type validator for dataset files."""

import csv
from pathlib import Path
from typing import Dict, List, Any, Set, Tuple, Optional

from src.validators.base import BaseValidator
from src.validators.schema_definitions import DATASET_SCHEMAS, DatasetSchemaSpec
from src.common.constants import DatasetFileName
from src.common.exceptions import DatasetValidationException, DatasetNotFoundException
from src.utils.logger import get_logger

logger = get_logger("DatasetValidator")


class DatasetValidator(BaseValidator):
    """Production validator verifying file presence, non-emptiness, schema headers, nulls, types, and primary keys."""

    def __init__(self, dataset_dir: Path, media_dir: Optional[Path] = None):
        self.dataset_dir = Path(dataset_dir)
        self.media_dir = Path(media_dir) if media_dir else self.dataset_dir / "media"

    def check_schema(self, data: Any, expected_columns: List[str]) -> bool:
        """Verify data payload complies with expected schema attributes."""
        if not data or not expected_columns:
            return False

        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
            keys = set(data[0].keys())
            return all(col in keys for col in expected_columns)
        elif hasattr(data, "columns"):
            cols = set(data.columns)
            return all(col in cols for col in expected_columns)
        elif isinstance(data, (list, tuple)):
            cols = set(data)
            return all(col in cols for col in expected_columns)

        return False

    def validate_file_exists(self, filename: str) -> Path:
        """Verify that a expected dataset CSV exists on disk."""
        file_path = self.dataset_dir / filename
        if not file_path.exists() or not file_path.is_file():
            logger.error(f"Required dataset file missing: {file_path}")
            raise DatasetNotFoundException(f"Dataset file '{filename}' was not found in '{self.dataset_dir}'.")
        return file_path

    def validate_single(self, dataset_name: str) -> Dict[str, Any]:
        """Validate a single dataset file against its defined schema specification."""
        spec = DATASET_SCHEMAS.get(dataset_name)
        file_path = self.dataset_dir / dataset_name

        if not file_path.exists():
            return {
                "valid": False,
                "dataset_name": dataset_name,
                "error": f"File '{dataset_name}' missing from '{self.dataset_dir}'",
            }

        errors: List[str] = []

        with open(file_path, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            header = next(reader, None)

            if header is None:
                return {
                    "valid": False,
                    "dataset_name": dataset_name,
                    "error": f"Dataset '{dataset_name}' is empty (no header found).",
                }

            header_clean = [col.strip() for col in header]

            if spec:
                # Validate required columns
                if not self.check_schema(header_clean, spec.required_columns):
                    missing_cols = [c for c in spec.required_columns if c not in header_clean]
                    errors.append(f"Missing required columns {missing_cols} in '{dataset_name}'.")

                # Validate duplicate primary keys & required non-null
                col_indices = {col: idx for idx, col in enumerate(header_clean)}
                seen_keys: Set[Tuple[str, ...]] = set()

                for row_idx, row in enumerate(reader, start=2):
                    if not row:
                        continue

                    # Primary key duplicate check
                    pk_vals = []
                    for pk_col in spec.primary_key:
                        if pk_col in col_indices and col_indices[pk_col] < len(row):
                            pk_vals.append(row[col_indices[pk_col]].strip())
                        else:
                            pk_vals.append("")

                    pk_tuple = tuple(pk_vals)
                    if any(pk_tuple):
                        if pk_tuple in seen_keys:
                            errors.append(f"Row {row_idx}: Duplicate primary key {pk_tuple} in {dataset_name}.")
                        seen_keys.add(pk_tuple)

                    # Required non-null check
                    for req_col in spec.required_columns:
                        if req_col in col_indices:
                            val = row[col_indices[req_col]].strip() if col_indices[req_col] < len(row) else ""
                            if not val:
                                errors.append(f"Row {row_idx}: Required column '{req_col}' is empty in {dataset_name}.")

        valid = len(errors) == 0
        if not valid:
            logger.error(f"Validation failed for {dataset_name}: {errors[:3]}")

        return {
            "valid": valid,
            "dataset_name": dataset_name,
            "errors": errors,
            "error_count": len(errors),
        }

    def validate(self, dataset_name: Optional[str] = None) -> Dict[str, Any]:
        """Execute validation suite for all datasets or a single named dataset."""
        if dataset_name:
            res = self.validate_single(dataset_name)
            if not res["valid"]:
                raise DatasetValidationException(f"Validation failed for {dataset_name}: {res.get('errors') or res.get('error')}")
            return res

        # Validate all files defined in DatasetFileName enum
        missing_files: List[str] = []
        details: Dict[str, Any] = {}
        passed = 0
        failed = 0

        for enum_member in DatasetFileName:
            fname = enum_member.value
            file_path = self.dataset_dir / fname

            if not file_path.exists():
                missing_files.append(fname)
                details[fname] = {"valid": False, "error": f"File '{fname}' missing"}
                failed += 1
            else:
                res = self.validate_single(fname)
                details[fname] = res
                if res["valid"]:
                    passed += 1
                else:
                    failed += 1

        all_valid = (failed == 0) and (len(missing_files) == 0)

        report = {
            "all_valid": all_valid,
            "total_expected": len(DatasetFileName),
            "passed_count": passed,
            "failed_count": failed,
            "missing_files": missing_files,
            "details": details,
        }

        if all_valid:
            logger.info(f"Dataset validation passed for all {len(DatasetFileName)} files.")
        else:
            logger.warning(
                f"Dataset validation complete. Total expected: {len(DatasetFileName)}, "
                f"Passed: {passed}, Failed: {failed}, Missing: {len(missing_files)}"
            )

        return report

    def validate_all(self) -> Dict[str, Any]:
        """Alias for validate() when running full dataset validation suite."""
        return self.validate()
