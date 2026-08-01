"""Dedicated loader for messages and sample_messages datasets."""

from pathlib import Path
from typing import List, Dict, Any, Optional

from src.loaders.csv_loader import CSVDataLoader
from src.models.records import MessageRecord
from src.common.constants import DatasetFileName
from src.utils.logger import get_logger

logger = get_logger("MessagesLoader")


class MessagesLoader:
    """Loader for messages.csv and sample_messages.csv."""

    def __init__(self, dataset_dir: Path):
        self.csv_loader = CSVDataLoader(dataset_dir)

    def load_messages(self, filename: str = DatasetFileName.MESSAGES.value) -> List[MessageRecord]:
        """Load messages dataset into strongly typed MessageRecord objects."""
        raw_rows = self.csv_loader.load(filename)
        records: List[MessageRecord] = []

        # Handle DataFrame or list of dicts
        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = MessageRecord.from_dict(row)
            records.append(record)

        logger.info(f"Loaded {len(records)} message records from {filename}")
        return records

    def load_sample_messages(self) -> List[MessageRecord]:
        """Load sample_messages.csv into MessageRecord objects."""
        return self.load_messages(filename=DatasetFileName.SAMPLE_MESSAGES.value)
