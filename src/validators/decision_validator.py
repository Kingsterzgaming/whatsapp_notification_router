"""Decision Object Validator verifying integrity of Step 4 routing decisions."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

from src.models.decision import DecisionObject
from src.utils.logger import get_logger

logger = get_logger("DecisionValidator")


@dataclass
class DecisionValidationReport:
    """Report detailing DecisionObject validation results."""

    total_evaluated: int = 0
    total_valid: int = 0
    total_invalid: int = 0
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    is_passed: bool = True

    def to_dict(self) -> Dict[str, Any]:
        """Serialize report to clean dictionary."""
        return {
            "total_evaluated": self.total_evaluated,
            "total_valid": self.total_valid,
            "total_invalid": self.total_invalid,
            "is_passed": self.is_passed,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class DecisionValidator:
    """Validator evaluating individual and bulk DecisionObjects against strict schema rules."""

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

    def validate_single(self, decision: DecisionObject) -> List[str]:
        """Validate a single DecisionObject. Return list of validation error strings if invalid."""
        errors: List[str] = []

        # 1. message_id check
        if not decision.message_id or not isinstance(decision.message_id, str) or not decision.message_id.strip():
            errors.append("Missing or empty 'message_id'")

        # 2. action check
        if not decision.action or decision.action not in self.ALLOWED_ACTIONS:
            errors.append(f"Invalid 'action' '{decision.action}'. Must be one of {sorted(list(self.ALLOWED_ACTIONS))}")

        # 3. message_type check
        if not decision.message_type or decision.message_type not in self.ALLOWED_MESSAGE_TYPES:
            errors.append(
                f"Invalid 'message_type' '{decision.message_type}'. Must be one of {sorted(list(self.ALLOWED_MESSAGE_TYPES))}"
            )

        # 4. reason check
        if not decision.reason or not isinstance(decision.reason, str) or not decision.reason.strip():
            errors.append("Missing or empty decision 'reason'")

        # 5. confidence check
        if decision.confidence is None or not isinstance(decision.confidence, (int, float)):
            errors.append("Missing or non-numeric 'confidence'")
        elif not (0.0 <= float(decision.confidence) <= 1.0):
            errors.append(f"Confidence value {decision.confidence} out of range [0.0, 1.0]")

        # 6. evidence_message_ids check
        if decision.evidence_message_ids is None or not isinstance(decision.evidence_message_ids, str):
            errors.append("Missing or invalid 'evidence_message_ids' (must be a string)")

        return errors

    def validate_bulk(self, decisions: List[DecisionObject]) -> DecisionValidationReport:
        """Validate a list of DecisionObjects and return a comprehensive report."""
        report = DecisionValidationReport(total_evaluated=len(decisions))
        seen_ids = set()

        for idx, decision in enumerate(decisions):
            if not isinstance(decision, DecisionObject):
                report.errors.append(f"Item at index {idx} is not a DecisionObject instance")
                report.total_invalid += 1
                continue

            errs = self.validate_single(decision)

            # Check duplicate message_id across decision list
            if decision.message_id:
                if decision.message_id in seen_ids:
                    errs.append(f"Duplicate message_id '{decision.message_id}' found in decision list")
                else:
                    seen_ids.add(decision.message_id)

            if errs:
                report.total_invalid += 1
                for err in errs:
                    report.errors.append(f"[MsgID: {decision.message_id or 'UNKNOWN'}]: {err}")
            else:
                report.total_valid += 1

        report.is_passed = (report.total_invalid == 0) and (report.total_evaluated > 0)
        logger.info(
            f"Decision Validation Complete | Evaluated: {report.total_evaluated} | "
            f"Valid: {report.total_valid} | Invalid: {report.total_invalid} | Passed: {report.is_passed}"
        )

        return report
