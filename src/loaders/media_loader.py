"""Dedicated loader for images and voice_notes datasets."""

from pathlib import Path
from typing import List

from src.loaders.csv_loader import CSVDataLoader
from src.models.records import ImageRecord, VoiceNoteRecord
from src.common.constants import DatasetFileName
from src.utils.logger import get_logger

logger = get_logger("MediaLoader")


class MediaLoader:
    """Loader for images.csv and voice_notes.csv."""

    def __init__(self, dataset_dir: Path):
        self.csv_loader = CSVDataLoader(dataset_dir)

    def load_images(self) -> List[ImageRecord]:
        """Load images dataset into ImageRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.IMAGES.value)
        records: List[ImageRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = ImageRecord.from_dict(row)
            records.append(record)

        logger.info(f"Loaded {len(records)} image records from {DatasetFileName.IMAGES.value}")
        return records

    def load_voice_notes(self) -> List[VoiceNoteRecord]:
        """Load voice notes dataset into VoiceNoteRecord objects."""
        raw_rows = self.csv_loader.load(DatasetFileName.VOICE_NOTES.value)
        records: List[VoiceNoteRecord] = []

        if hasattr(raw_rows, "to_dict"):
            raw_dicts = raw_rows.to_dict(orient="records")
        else:
            raw_dicts = raw_rows

        for row in raw_dicts:
            record = VoiceNoteRecord.from_dict(row)
            records.append(record)

        logger.info(f"Loaded {len(records)} voice note records from {DatasetFileName.VOICE_NOTES.value}")
        return records
