"""Media file path resolution and existence verification utility."""

from pathlib import Path
from typing import Dict, Any, Optional, Tuple, List

from src.models.records import ImageRecord, VoiceNoteRecord
from src.utils.logger import get_logger

logger = get_logger("MediaResolver")


class MediaResolver:
    """Resolves and verifies media attachments against physical files on disk."""

    def __init__(self, dataset_dir: Path):
        self.dataset_dir = Path(dataset_dir).resolve()

    def resolve_image(self, image_record: ImageRecord) -> Dict[str, Any]:
        """Resolve physical location for an ImageRecord and verify existence."""
        rel_path = image_record.file_path
        abs_path = (self.dataset_dir / rel_path).resolve()

        exists = abs_path.exists() and abs_path.is_file()
        if not exists:
            logger.warning(
                f"Missing media file: Image ID '{image_record.image_id}' at expected path '{abs_path}'"
            )

        return {
            "media_id": image_record.image_id,
            "media_type": "image",
            "file_path": rel_path,
            "absolute_path": str(abs_path),
            "exists": exists,
            "file_size_bytes": abs_path.stat().st_size if exists else 0,
        }

    def resolve_voice_note(self, voice_record: VoiceNoteRecord) -> Dict[str, Any]:
        """Resolve physical location for a VoiceNoteRecord and verify existence."""
        rel_path = voice_record.file_path
        abs_path = (self.dataset_dir / rel_path).resolve()

        exists = abs_path.exists() and abs_path.is_file()
        if not exists:
            logger.warning(
                f"Missing media file: Voice Note ID '{voice_record.voice_note_id}' at expected path '{abs_path}'"
            )

        return {
            "media_id": voice_record.voice_note_id,
            "media_type": "voice_note",
            "file_path": rel_path,
            "absolute_path": str(abs_path),
            "exists": exists,
            "file_size_bytes": abs_path.stat().st_size if exists else 0,
        }

    def audit_all_media(
        self, images: List[ImageRecord], voice_notes: List[VoiceNoteRecord]
    ) -> Dict[str, Any]:
        """Audit all registered image and voice note assets in the dataset."""
        image_results = [self.resolve_image(img) for img in images]
        voice_results = [self.resolve_voice_note(vn) for vn in voice_notes]

        missing_images = [img for img in image_results if not img["exists"]]
        missing_voices = [vn for vn in voice_results if not vn["exists"]]

        total_files = len(image_results) + len(voice_results)
        missing_count = len(missing_images) + len(missing_voices)

        report = {
            "total_media_registered": total_files,
            "images_registered": len(image_results),
            "voice_notes_registered": len(voice_results),
            "missing_count": missing_count,
            "missing_images": missing_images,
            "missing_voice_notes": missing_voices,
            "all_media_found": missing_count == 0,
        }

        if missing_count > 0:
            logger.warning(
                f"Media audit complete. Registered: {total_files}, Missing files: {missing_count}"
            )
        else:
            logger.info(f"Media audit complete. All {total_files} registered media files exist on disk.")

        return report
