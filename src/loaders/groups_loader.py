"""Dedicated loader for groups and group_members datasets."""

from pathlib import Path
from typing import List, Tuple

from src.loaders.csv_loader import CSVDataLoader
from src.models.records import GroupRecord, GroupMemberRecord
from src.common.constants import DatasetFileName
from src.utils.logger import get_logger

logger = get_logger("GroupsLoader")


class GroupsLoader:
    """Loader for groups.csv and group_members.csv."""

    def __init__(self, dataset_dir: Path):
        self.csv_loader = CSVDataLoader(dataset_dir)

    def load_groups(self) -> List[GroupRecord]:
        """Load groups dataset into GroupRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.GROUPS.value)
        records: List[GroupRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = GroupRecord.from_dict(row)
            records.append(record)

        logger.info(f"Loaded {len(records)} group records from {DatasetFileName.GROUPS.value}")
        return records

    def load_group_members(self) -> List[GroupMemberRecord]:
        """Load group_members dataset into GroupMemberRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.GROUP_MEMBERS.value)
        records: List[GroupMemberRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = GroupMemberRecord.from_dict(row)
            records.append(record)

        logger.info(
            f"Loaded {len(records)} group member records from {DatasetFileName.GROUP_MEMBERS.value}"
        )
        return records
