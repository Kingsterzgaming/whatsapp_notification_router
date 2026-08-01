"""Schema definitions for each dataset file in the WhatsApp Router system."""

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple
from src.common.constants import DatasetFileName


@dataclass
class DatasetSchemaSpec:
    """Specification of expected schema attributes for a CSV dataset."""

    file_name: str
    expected_columns: List[str]
    required_columns: List[str]
    primary_key: Tuple[str, ...]
    data_types: Dict[str, str] = field(default_factory=dict)


DATASET_SCHEMAS: Dict[str, DatasetSchemaSpec] = {
    DatasetFileName.MESSAGES.value: DatasetSchemaSpec(
        file_name=DatasetFileName.MESSAGES.value,
        expected_columns=[
            "message_id",
            "user_id",
            "conversation_type",
            "group_id",
            "business_id",
            "sender_user_id",
            "created_at",
            "message_text",
            "media_type",
            "media_id",
            "forwarded_count",
        ],
        required_columns=["message_id", "user_id", "conversation_type", "created_at"],
        primary_key=("message_id",),
        data_types={"forwarded_count": "int"},
    ),
    DatasetFileName.SAMPLE_MESSAGES.value: DatasetSchemaSpec(
        file_name=DatasetFileName.SAMPLE_MESSAGES.value,
        expected_columns=[
            "message_id",
            "user_id",
            "conversation_type",
            "group_id",
            "business_id",
            "sender_user_id",
            "created_at",
            "message_text",
            "media_type",
            "media_id",
            "forwarded_count",
            "action",
            "message_type",
            "reason",
            "confidence",
            "evidence_message_ids",
        ],
        required_columns=["message_id", "user_id", "conversation_type", "created_at"],
        primary_key=("message_id",),
        data_types={"forwarded_count": "int", "confidence": "float"},
    ),
    DatasetFileName.USERS.value: DatasetSchemaSpec(
        file_name=DatasetFileName.USERS.value,
        expected_columns=[
            "user_id",
            "do_not_disturb_window",
            "messages_opened_30d",
            "messages_replied_30d",
            "notifications_dismissed_30d",
            "messages_reported_30d",
        ],
        required_columns=["user_id"],
        primary_key=("user_id",),
        data_types={
            "messages_opened_30d": "int",
            "messages_replied_30d": "int",
            "notifications_dismissed_30d": "int",
            "messages_reported_30d": "int",
        },
    ),
    DatasetFileName.GROUPS.value: DatasetSchemaSpec(
        file_name=DatasetFileName.GROUPS.value,
        expected_columns=[
            "group_id",
            "group_name",
            "group_type",
            "member_count",
            "admin_count",
            "created_at",
            "messages_30d",
        ],
        required_columns=["group_id", "group_name"],
        primary_key=("group_id",),
        data_types={"member_count": "int", "admin_count": "int", "messages_30d": "int"},
    ),
    DatasetFileName.GROUP_MEMBERS.value: DatasetSchemaSpec(
        file_name=DatasetFileName.GROUP_MEMBERS.value,
        expected_columns=[
            "group_id",
            "user_id",
            "role",
            "joined_at",
            "messages_sent_30d",
            "messages_read_30d",
            "replies_sent_30d",
            "notifications_dismissed_30d",
            "group_muted_by_user",
        ],
        required_columns=["group_id", "user_id"],
        primary_key=("group_id", "user_id"),
        data_types={
            "messages_sent_30d": "int",
            "messages_read_30d": "int",
            "replies_sent_30d": "int",
            "notifications_dismissed_30d": "int",
            "group_muted_by_user": "bool",
        },
    ),
    DatasetFileName.BUSINESS_ACCOUNTS.value: DatasetSchemaSpec(
        file_name=DatasetFileName.BUSINESS_ACCOUNTS.value,
        expected_columns=[
            "business_id",
            "display_name",
            "brand_name",
            "category",
            "verified",
            "official_domain",
            "domain_used_by_sender",
            "account_age_days",
            "messages_sent_30d",
            "user_reports_30d",
            "domain_used_by_sender_age_days",
        ],
        required_columns=["business_id", "display_name"],
        primary_key=("business_id",),
        data_types={
            "verified": "bool",
            "account_age_days": "int",
            "messages_sent_30d": "int",
            "user_reports_30d": "int",
            "domain_used_by_sender_age_days": "int",
        },
    ),
    DatasetFileName.USER_BUSINESS_HISTORY.value: DatasetSchemaSpec(
        file_name=DatasetFileName.USER_BUSINESS_HISTORY.value,
        expected_columns=[
            "user_id",
            "business_id",
            "why_user_knows_account",
            "last_activity_at",
            "allows_promotions",
            "promotions_opted_out_at",
            "activity_count_180d",
            "messages_opened_30d",
            "messages_dismissed_30d",
            "messages_replied_30d",
            "last_reply_at",
        ],
        required_columns=["user_id", "business_id"],
        primary_key=("user_id", "business_id"),
        data_types={
            "allows_promotions": "bool",
            "activity_count_180d": "int",
            "messages_opened_30d": "int",
            "messages_dismissed_30d": "int",
            "messages_replied_30d": "int",
        },
    ),
    DatasetFileName.MESSAGE_HISTORY.value: DatasetSchemaSpec(
        file_name=DatasetFileName.MESSAGE_HISTORY.value,
        expected_columns=[
            "message_id",
            "user_id",
            "conversation_type",
            "group_id",
            "business_id",
            "sender_user_id",
            "created_at",
            "message_text",
            "media_type",
            "media_id",
            "forwarded_count",
        ],
        required_columns=["message_id", "user_id", "conversation_type", "created_at"],
        primary_key=("message_id",),
        data_types={"forwarded_count": "int"},
    ),
    DatasetFileName.MESSAGE_EVENTS.value: DatasetSchemaSpec(
        file_name=DatasetFileName.MESSAGE_EVENTS.value,
        expected_columns=[
            "user_id",
            "message_id",
            "message_opened",
            "message_replied",
            "reaction_time_minutes",
            "notification_dismissed",
            "muted_after_message",
            "message_reported",
        ],
        required_columns=["user_id", "message_id"],
        primary_key=("user_id", "message_id"),
        data_types={
            "message_opened": "bool",
            "message_replied": "bool",
            "reaction_time_minutes": "float",
            "notification_dismissed": "bool",
            "muted_after_message": "bool",
            "message_reported": "bool",
        },
    ),
    DatasetFileName.IMAGES.value: DatasetSchemaSpec(
        file_name=DatasetFileName.IMAGES.value,
        expected_columns=["image_id", "file_path"],
        required_columns=["image_id", "file_path"],
        primary_key=("image_id",),
    ),
    DatasetFileName.VOICE_NOTES.value: DatasetSchemaSpec(
        file_name=DatasetFileName.VOICE_NOTES.value,
        expected_columns=["voice_note_id", "file_path"],
        required_columns=["voice_note_id", "file_path"],
        primary_key=("voice_note_id",),
    ),
    DatasetFileName.DAILY_NOTIFICATION_SUMMARY.value: DatasetSchemaSpec(
        file_name=DatasetFileName.DAILY_NOTIFICATION_SUMMARY.value,
        expected_columns=["user_id", "date", "notifications_sent", "notifications_dismissed"],
        required_columns=["user_id", "date"],
        primary_key=("user_id", "date"),
        data_types={"notifications_sent": "int", "notifications_dismissed": "int"},
    ),
}
