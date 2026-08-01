"""Dedicated loader for business_accounts and user_business_history datasets."""

from pathlib import Path
from typing import List

from src.loaders.csv_loader import CSVDataLoader
from src.models.records import BusinessAccountRecord, UserBusinessHistoryRecord
from src.common.constants import DatasetFileName
from src.utils.logger import get_logger

logger = get_logger("BusinessLoader")


class BusinessLoader:
    """Loader for business_accounts.csv and user_business_history.csv."""

    def __init__(self, dataset_dir: Path):
        self.csv_loader = CSVDataLoader(dataset_dir)

    def load_business_accounts(self) -> List[BusinessAccountRecord]:
        """Load business accounts dataset into BusinessAccountRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.BUSINESS_ACCOUNTS.value)
        records: List[BusinessAccountRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = BusinessAccountRecord.from_dict(row)
            records.append(record)

        logger.info(
            f"Loaded {len(records)} business account records from {DatasetFileName.BUSINESS_ACCOUNTS.value}"
        )
        return records

    def load_user_business_history(self) -> List[UserBusinessHistoryRecord]:
        """Load user-business interaction history dataset into UserBusinessHistoryRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.USER_BUSINESS_HISTORY.value)
        records: List[UserBusinessHistoryRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = UserBusinessHistoryRecord.from_dict(row)
            records.append(record)

        logger.info(
            f"Loaded {len(records)} user-business history records from {DatasetFileName.USER_BUSINESS_HISTORY.value}"
        )
        return records
