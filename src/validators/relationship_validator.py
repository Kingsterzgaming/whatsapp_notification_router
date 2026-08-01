"""Validator for entity relationship consistency across dataset tables."""

from typing import Dict, List, Any
from src.cache.dataset_cache import DatasetCache
from src.utils.logger import get_logger

logger = get_logger("RelationshipValidator")


class RelationshipValidator:
    """Validates referential integrity and foreign key relationships between datasets."""

    def __init__(self, cache: DatasetCache):
        self.cache = cache

    def validate_relationships(self) -> Dict[str, Any]:
        """Perform relationship integrity checks across all cached entities."""
        errors: List[str] = []
        warnings: List[str] = []

        # 1. Validate Group Members references
        for (group_id, user_id), gm in self.cache.group_members.items():
            if group_id not in self.cache.groups:
                errors.append(
                    f"group_members.csv references non-existent group_id '{group_id}' for user '{user_id}'"
                )
            if user_id not in self.cache.users:
                warnings.append(
                    f"group_members.csv references user_id '{user_id}' not found in users.csv"
                )

        # 2. Validate User Business History references
        for (user_id, business_id), ubh in self.cache.user_business_history.items():
            if business_id not in self.cache.businesses:
                errors.append(
                    f"user_business_history.csv references non-existent business_id '{business_id}' for user '{user_id}'"
                )
            if user_id not in self.cache.users:
                warnings.append(
                    f"user_business_history.csv references user_id '{user_id}' not found in users.csv"
                )

        # 3. Validate Messages receiver & entity references
        for msg in self.cache.messages + self.cache.sample_messages:
            if msg.user_id and msg.user_id not in self.cache.users:
                warnings.append(
                    f"Message '{msg.message_id}' receiver user_id '{msg.user_id}' not found in users.csv"
                )

            if msg.sender_user_id and msg.sender_user_id not in self.cache.users:
                warnings.append(
                    f"Message '{msg.message_id}' sender_user_id '{msg.sender_user_id}' not found in users.csv"
                )

            if msg.group_id and msg.group_id not in self.cache.groups:
                errors.append(
                    f"Message '{msg.message_id}' group_id '{msg.group_id}' not found in groups.csv"
                )

            if msg.business_id and msg.business_id not in self.cache.businesses:
                errors.append(
                    f"Message '{msg.message_id}' business_id '{msg.business_id}' not found in business_accounts.csv"
                )

            # Media references
            if msg.media_id:
                if msg.media_type == "image" and msg.media_id not in self.cache.images:
                    errors.append(
                        f"Message '{msg.message_id}' image media_id '{msg.media_id}' not found in images.csv"
                    )
                elif msg.media_type in ("voice_note", "audio") and msg.media_id not in self.cache.voice_notes:
                    errors.append(
                        f"Message '{msg.message_id}' voice_note media_id '{msg.media_id}' not found in voice_notes.csv"
                    )

        valid = len(errors) == 0
        report = {
            "valid": valid,
            "error_count": len(errors),
            "warning_count": len(warnings),
            "errors": errors,
            "warnings": warnings,
        }

        if valid:
            logger.info("Relationship validation completed successfully with no critical errors.")
        else:
            logger.error(f"Relationship validation found {len(errors)} errors and {len(warnings)} warnings.")

        return report
