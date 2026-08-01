"""Dedicated loader for message history, message events, and notification summary datasets."""

from pathlib import Path
from typing import List

from src.loaders.csv_loader import CSVDataLoader
from src.models.records import (
    MessageHistoryRecord,
    MessageEventRecord,
    DailyNotificationSummaryRecord,
)
from src.common.constants import DatasetFileName
from src.utils.logger import get_logger

logger = get_logger("HistoryLoader")


class HistoryLoader:
    """Loader for message_history.csv, message_events.csv, and daily_notification_summary.csv."""

    def __init__(self, dataset_dir: Path):
        self.csv_loader = CSVDataLoader(dataset_dir)

    def load_message_history(self) -> List[MessageHistoryRecord]:
        """Load message history dataset into MessageHistoryRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.MESSAGE_HISTORY.value)
        records: List[MessageHistoryRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = MessageHistoryRecord.from_dict(row)
            records.append(record)

        logger.info(
            f"Loaded {len(records)} message history records from {DatasetFileName.MESSAGE_HISTORY.value}"
        )
        return records

    def load_message_events(self) -> List[MessageEventRecord]:
        """Load message events dataset into MessageEventRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.MESSAGE_EVENTS.value)
        records: List[MessageEventRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = MessageEventRecord.from_dict(row)
            records.append(record)

        logger.info(
            f"Loaded {len(records)} message event records from {DatasetFileName.MESSAGE_EVENTS.value}"
        )
        return records

    def load_daily_notification_summary(self) -> List[DailyNotificationSummaryRecord]:
        """Load daily notification summary dataset into DailyNotificationSummaryRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.DAILY_NOTIFICATION_SUMMARY.value)
        records: List[DailyNotificationSummaryRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = DailyNotificationSummaryRecord.from_dict(row)
            records.append(record)

        logger.info(
            f"Loaded {len(records)} daily notification summary records from {DatasetFileName.DAILY_NOTIFICATION_SUMMARY.value}"
        )
        return records
