"""Dedicated loader for users dataset."""

from pathlib import Path
from typing import List

from src.loaders.csv_loader import CSVDataLoader
from src.models.records import UserRecord
from src.common.constants import DatasetFileName
from src.utils.logger import get_logger

logger = get_logger("UsersLoader")


class UsersLoader:
    """Loader for users.csv."""

    def __init__(self, dataset_dir: Path):
        self.csv_loader = CSVDataLoader(dataset_dir)

    def load_users(self) -> List[UserRecord]:
        """Load users dataset into UserRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.USERS.value)
        records: List[UserRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = UserRecord.from_dict(row)
            records.append(record)

        logger.info(f"Loaded {len(records)} user records from {DatasetFileName.USERS.value}")
        return records
