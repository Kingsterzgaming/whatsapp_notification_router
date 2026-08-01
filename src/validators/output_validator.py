"""Output CSV Validator enforcing strict competition submission constraints."""

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any, Set, Optional

from src.utils.logger import get_logger

logger = get_logger("OutputCSVValidator")


@dataclass
class OutputValidationReport:
    """Report detailing output.csv validation metrics and errors."""

    output_path: str = ""
    row_count: int = 0
    expected_row_count: int = 0
    is_passed: bool = True
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize report to clean dictionary."""
        return {
            "output_path": self.output_path,
            "row_count": self.row_count,
            "expected_row_count": self.expected_row_count,
            "is_passed": self.is_passed,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class OutputCSVValidator:
    """Validator inspecting output.csv file against exact competition specifications."""

    EXPECTED_HEADER = [
        "message_id",
        "action",
        "message_type",
        "reason",
        "confidence",
        "evidence_message_ids",
    ]

    ALLOWED_ACTIONS = {"notify", "digest", "mute"}
    ALLOWED_MESSAGE_TYPES = {
        "personal",
        "urgent",
        "event",
        "payment",
        "business_update",
        "promotion",
        "greeting",
        "forward",
        "spam",
        "scam",
        "unknown",
    }

    def validate_file(
        self,
        output_csv_path: str,
        expected_message_ids: Optional[Set[str]] = None,
    ) -> OutputValidationReport:
        """Validate output.csv structure, columns, labels, encoding, and row counts."""
        path = Path(output_csv_path)
        report = OutputValidationReport(output_path=str(path))

        # 1. Existence check
        if not path.exists() or not path.is_file():
            report.is_passed = False
            report.errors.append(f"Output CSV file does not exist at '{output_csv_path}'")
            return report

        # 2. UTF-8 Encoding & CSV Reading
        rows: List[Dict[str, str]] = []
        try:
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader, None)

                # Check Header Exact Match and Order
                if header != self.EXPECTED_HEADER:
                    report.is_passed = False
                    report.errors.append(
                        f"Header mismatch. Expected exact order: {self.EXPECTED_HEADER}, got: {header}"
                    )

                # Read data rows
                f.seek(0)
                dict_reader = csv.DictReader(f)
                for row in dict_reader:
                    rows.append(row)

        except UnicodeDecodeError:
            report.is_passed = False
            report.errors.append("File is not valid UTF-8 encoded")
            return report
        except Exception as e:
            report.is_passed = False
            report.errors.append(f"Failed to read CSV file: {str(e)}")
            return report

        report.row_count = len(rows)
        if expected_message_ids is not None:
            report.expected_row_count = len(expected_message_ids)

        # 3. Row-level validations
        seen_ids: Set[str] = set()

        for line_num, row in enumerate(rows, start=2):  # Line 1 is header
            msg_id = row.get("message_id", "").strip()
            action = row.get("action", "").strip()
            msg_type = row.get("message_type", "").strip()
            reason = row.get("reason", "").strip()
            confidence_str = row.get("confidence", "").strip()
            evidence = row.get("evidence_message_ids", "").strip()

            # message_id check
            if not msg_id:
                report.errors.append(f"Line {line_num}: Empty 'message_id'")
            elif msg_id in seen_ids:
                report.errors.append(f"Line {line_num}: Duplicate 'message_id' '{msg_id}'")
            else:
                seen_ids.add(msg_id)

            # action check
            if action not in self.ALLOWED_ACTIONS:
                report.errors.append(
                    f"Line {line_num} [MsgID: {msg_id}]: Invalid action '{action}'. Must be one of {sorted(list(self.ALLOWED_ACTIONS))}"
                )

            # message_type check
            if msg_type not in self.ALLOWED_MESSAGE_TYPES:
                report.errors.append(
                    f"Line {line_num} [MsgID: {msg_id}]: Invalid message_type '{msg_type}'. Must be one of {sorted(list(self.ALLOWED_MESSAGE_TYPES))}"
                )

            # reason check
            if not reason:
                report.errors.append(f"Line {line_num} [MsgID: {msg_id}]: Empty 'reason'")

            # confidence check
            try:
                conf = float(confidence_str)
                if not (0.0 <= conf <= 1.0):
                    report.errors.append(
                        f"Line {line_num} [MsgID: {msg_id}]: Confidence value {conf} out of range [0.0, 1.0]"
                    )
            except ValueError:
                report.errors.append(
                    f"Line {line_num} [MsgID: {msg_id}]: Non-numeric confidence value '{confidence_str}'"
                )

            # evidence check
            if not evidence:
                report.errors.append(
                    f"Line {line_num} [MsgID: {msg_id}]: Empty 'evidence_message_ids' field (must be 'none' or semicolon-separated IDs)"
                )

        # 4. Message ID Coverage vs expected_message_ids
        if expected_message_ids is not None:
            missing_ids = expected_message_ids - seen_ids
            extra_ids = seen_ids - expected_message_ids

            if missing_ids:
                report.errors.append(
                    f"Missing {len(missing_ids)} message IDs from output.csv: {sorted(list(missing_ids))[:5]}..."
                )
            if extra_ids:
                report.errors.append(
                    f"Found {len(extra_ids)} extra message IDs not present in messages.csv: {sorted(list(extra_ids))[:5]}..."
                )

            if len(seen_ids) != len(expected_message_ids):
                report.errors.append(
                    f"Row count mismatch. Expected {len(expected_message_ids)} rows, got {len(seen_ids)} rows"
                )

        report.is_passed = (len(report.errors) == 0)
        logger.info(
            f"Output CSV Validation | File: {output_csv_path} | Rows: {report.row_count} | Passed: {report.is_passed}"
        )

        return report
