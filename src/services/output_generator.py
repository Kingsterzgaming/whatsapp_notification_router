"""Output Generator converting DecisionObjects into strictly structured output.csv files."""

import csv
from pathlib import Path
from typing import List, Dict, Any, Optional

from src.services.base import BaseService
from src.models.decision import DecisionObject
from src.config.settings import get_settings
from src.utils.logger import get_logger

logger = get_logger("OutputGenerator")


class OutputGenerator(BaseService):
    """Service formatting and writing DecisionObjects to competition submission output.csv."""

    FIELDNAMES = [
        "message_id",
        "action",
        "message_type",
        "reason",
        "confidence",
        "evidence_message_ids",
    ]

    def __init__(self):
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize generator service."""
        self._is_initialized = True
        logger.info("OutputGenerator initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "OutputGenerator",
            "initialized": self._is_initialized,
            "fieldnames": self.FIELDNAMES,
        }

    def generate_csv(
        self,
        decisions: List[DecisionObject],
        target_path: Optional[str] = None,
        secondary_path: Optional[str] = None,
    ) -> List[str]:
        """Write DecisionObjects to output.csv at primary and optional secondary file paths.

        Returns list of absolute path strings where the file was written.
        """
        if not self._is_initialized:
            self.initialize()

        settings = get_settings()

        # Determine target file paths
        primary = Path(target_path) if target_path else settings.root_dir / "output.csv"
        secondary = Path(secondary_path) if secondary_path else settings.output_dir / "output.csv"

        paths_to_write = [primary]
        if secondary.resolve() != primary.resolve():
            paths_to_write.append(secondary)

        written_paths: List[str] = []

        for path in paths_to_write:
            # Ensure parent directory exists
            path.parent.mkdir(parents=True, exist_ok=True)

            try:
                with open(path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(
                        f,
                        fieldnames=self.FIELDNAMES,
                        quoting=csv.QUOTE_MINIMAL,
                        lineterminator="\n",
                    )
                    writer.writeheader()

                    for decision in decisions:
                        conf_val = round(float(decision.confidence), 4)
                        evidence_str = decision.evidence_message_ids.strip() if decision.evidence_message_ids else "none"

                        row = {
                            "message_id": decision.message_id,
                            "action": decision.action,
                            "message_type": decision.message_type,
                            "reason": decision.reason,
                            "confidence": str(conf_val),
                            "evidence_message_ids": evidence_str,
                        }
                        writer.writerow(row)

                written_paths.append(str(path.resolve()))
                logger.info(f"Successfully wrote {len(decisions)} rows to '{path.resolve()}'")

            except Exception as e:
                logger.error(f"Failed to write output.csv to '{path}': {str(e)}")
                raise IOError(f"Output generation failed for path '{path}': {str(e)}")

        return written_paths
