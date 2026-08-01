"""Strongly-typed dataclasses for all competition dataset records."""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class MessageRecord:
    """Record model for incoming messages (from messages.csv or sample_messages.csv)."""

    message_id: str
    user_id: str
    conversation_type: str
    group_id: Optional[str] = None
    business_id: Optional[str] = None
    sender_user_id: Optional[str] = None
    created_at: str = ""
    message_text: str = ""
    media_type: Optional[str] = None
    media_id: Optional[str] = None
    forwarded_count: int = 0
    # Optional ground truth / benchmark fields (sample_messages.csv)
    action: Optional[str] = None
    message_type: Optional[str] = None
    reason: Optional[str] = None
    confidence: Optional[float] = None
    evidence_message_ids: Optional[str] = None
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageRecord":
        f_count = 0
        if data.get("forwarded_count"):
            try:
                f_count = int(data["forwarded_count"])
            except ValueError:
                f_count = 0

        conf = None
        if data.get("confidence"):
            try:
                conf = float(data["confidence"])
            except ValueError:
                conf = None

        return cls(
            message_id=str(data.get("message_id", "")).strip(),
            user_id=str(data.get("user_id", "")).strip(),
            conversation_type=str(data.get("conversation_type", "")).strip(),
            group_id=str(data.get("group_id", "")).strip() or None,
            business_id=str(data.get("business_id", "")).strip() or None,
            sender_user_id=str(data.get("sender_user_id", "")).strip() or None,
            created_at=str(data.get("created_at", "")).strip(),
            message_text=str(data.get("message_text", "")),
            media_type=str(data.get("media_type", "")).strip() or None,
            media_id=str(data.get("media_id", "")).strip() or None,
            forwarded_count=f_count,
            action=str(data.get("action", "")).strip() or None,
            message_type=str(data.get("message_type", "")).strip() or None,
            reason=str(data.get("reason", "")).strip() or None,
            confidence=conf,
            evidence_message_ids=str(data.get("evidence_message_ids", "")).strip() or None,
            raw_data=data,
        )


@dataclass
class UserRecord:
    """Record model for user profiles (from users.csv)."""

    user_id: str
    do_not_disturb_window: Optional[str] = None
    messages_opened_30d: int = 0
    messages_replied_30d: int = 0
    notifications_dismissed_30d: int = 0
    messages_reported_30d: int = 0
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserRecord":
        def safe_int(val: Any) -> int:
            try:
                return int(val) if val not in (None, "") else 0
            except ValueError:
                return 0

        return cls(
            user_id=str(data.get("user_id", "")).strip(),
            do_not_disturb_window=str(data.get("do_not_disturb_window", "")).strip() or None,
            messages_opened_30d=safe_int(data.get("messages_opened_30d")),
            messages_replied_30d=safe_int(data.get("messages_replied_30d")),
            notifications_dismissed_30d=safe_int(data.get("notifications_dismissed_30d")),
            messages_reported_30d=safe_int(data.get("messages_reported_30d")),
            raw_data=data,
        )


@dataclass
class GroupRecord:
    """Record model for group details (from groups.csv)."""

    group_id: str
    group_name: str
    group_type: Optional[str] = None
    member_count: int = 0
    admin_count: int = 0
    created_at: str = ""
    messages_30d: int = 0
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GroupRecord":
        def safe_int(val: Any) -> int:
            try:
                return int(val) if val not in (None, "") else 0
            except ValueError:
                return 0

        return cls(
            group_id=str(data.get("group_id", "")).strip(),
            group_name=str(data.get("group_name", "")).strip(),
            group_type=str(data.get("group_type", "")).strip() or None,
            member_count=safe_int(data.get("member_count")),
            admin_count=safe_int(data.get("admin_count")),
            created_at=str(data.get("created_at", "")).strip(),
            messages_30d=safe_int(data.get("messages_30d")),
            raw_data=data,
        )


@dataclass
class GroupMemberRecord:
    """Record model for group member relationship (from group_members.csv)."""

    group_id: str
    user_id: str
    role: str = "member"
    joined_at: str = ""
    messages_sent_30d: int = 0
    messages_read_30d: int = 0
    replies_sent_30d: int = 0
    notifications_dismissed_30d: int = 0
    group_muted_by_user: bool = False
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GroupMemberRecord":
        def safe_int(val: Any) -> int:
            try:
                return int(val) if val not in (None, "") else 0
            except ValueError:
                return 0

        muted = str(data.get("group_muted_by_user", "0")).strip() in ("1", "true", "True")

        return cls(
            group_id=str(data.get("group_id", "")).strip(),
            user_id=str(data.get("user_id", "")).strip(),
            role=str(data.get("role", "member")).strip(),
            joined_at=str(data.get("joined_at", "")).strip(),
            messages_sent_30d=safe_int(data.get("messages_sent_30d")),
            messages_read_30d=safe_int(data.get("messages_read_30d")),
            replies_sent_30d=safe_int(data.get("replies_sent_30d")),
            notifications_dismissed_30d=safe_int(data.get("notifications_dismissed_30d")),
            group_muted_by_user=muted,
            raw_data=data,
        )


@dataclass
class BusinessAccountRecord:
    """Record model for business account metadata (from business_accounts.csv)."""

    business_id: str
    display_name: str
    brand_name: Optional[str] = None
    category: Optional[str] = None
    verified: bool = False
    official_domain: Optional[str] = None
    domain_used_by_sender: Optional[str] = None
    account_age_days: int = 0
    messages_sent_30d: int = 0
    user_reports_30d: int = 0
    domain_used_by_sender_age_days: int = 0
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BusinessAccountRecord":
        def safe_int(val: Any) -> int:
            try:
                return int(val) if val not in (None, "") else 0
            except ValueError:
                return 0

        is_verified = str(data.get("verified", "0")).strip() in ("1", "true", "True")

        return cls(
            business_id=str(data.get("business_id", "")).strip(),
            display_name=str(data.get("display_name", "")).strip(),
            brand_name=str(data.get("brand_name", "")).strip() or None,
            category=str(data.get("category", "")).strip() or None,
            verified=is_verified,
            official_domain=str(data.get("official_domain", "")).strip() or None,
            domain_used_by_sender=str(data.get("domain_used_by_sender", "")).strip() or None,
            account_age_days=safe_int(data.get("account_age_days")),
            messages_sent_30d=safe_int(data.get("messages_sent_30d")),
            user_reports_30d=safe_int(data.get("user_reports_30d")),
            domain_used_by_sender_age_days=safe_int(data.get("domain_used_by_sender_age_days")),
            raw_data=data,
        )


@dataclass
class UserBusinessHistoryRecord:
    """Record model for user-business interaction history (from user_business_history.csv)."""

    user_id: str
    business_id: str
    why_user_knows_account: Optional[str] = None
    last_activity_at: Optional[str] = None
    allows_promotions: bool = True
    promotions_opted_out_at: Optional[str] = None
    activity_count_180d: int = 0
    messages_opened_30d: int = 0
    messages_dismissed_30d: int = 0
    messages_replied_30d: int = 0
    last_reply_at: Optional[str] = None
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserBusinessHistoryRecord":
        def safe_int(val: Any) -> int:
            try:
                return int(val) if val not in (None, "") else 0
            except ValueError:
                return 0

        allows_promo = str(data.get("allows_promotions", "1")).strip() in ("1", "true", "True")

        return cls(
            user_id=str(data.get("user_id", "")).strip(),
            business_id=str(data.get("business_id", "")).strip(),
            why_user_knows_account=str(data.get("why_user_knows_account", "")).strip() or None,
            last_activity_at=str(data.get("last_activity_at", "")).strip() or None,
            allows_promotions=allows_promo,
            promotions_opted_out_at=str(data.get("promotions_opted_out_at", "")).strip() or None,
            activity_count_180d=safe_int(data.get("activity_count_180d")),
            messages_opened_30d=safe_int(data.get("messages_opened_30d")),
            messages_dismissed_30d=safe_int(data.get("messages_dismissed_30d")),
            messages_replied_30d=safe_int(data.get("messages_replied_30d")),
            last_reply_at=str(data.get("last_reply_at", "")).strip() or None,
            raw_data=data,
        )


@dataclass
class MessageHistoryRecord:
    """Record model for historical messages (from message_history.csv)."""

    message_id: str
    user_id: str
    conversation_type: str
    group_id: Optional[str] = None
    business_id: Optional[str] = None
    sender_user_id: Optional[str] = None
    created_at: str = ""
    message_text: str = ""
    media_type: Optional[str] = None
    media_id: Optional[str] = None
    forwarded_count: int = 0
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageHistoryRecord":
        f_count = 0
        if data.get("forwarded_count"):
            try:
                f_count = int(data["forwarded_count"])
            except ValueError:
                f_count = 0

        return cls(
            message_id=str(data.get("message_id", "")).strip(),
            user_id=str(data.get("user_id", "")).strip(),
            conversation_type=str(data.get("conversation_type", "")).strip(),
            group_id=str(data.get("group_id", "")).strip() or None,
            business_id=str(data.get("business_id", "")).strip() or None,
            sender_user_id=str(data.get("sender_user_id", "")).strip() or None,
            created_at=str(data.get("created_at", "")).strip(),
            message_text=str(data.get("message_text", "")),
            media_type=str(data.get("media_type", "")).strip() or None,
            media_id=str(data.get("media_id", "")).strip() or None,
            forwarded_count=f_count,
            raw_data=data,
        )


@dataclass
class MessageEventRecord:
    """Record model for message events and user reactions (from message_events.csv)."""

    user_id: str
    message_id: str
    message_opened: bool = False
    message_replied: bool = False
    reaction_time_minutes: Optional[float] = None
    notification_dismissed: bool = False
    muted_after_message: bool = False
    message_reported: bool = False
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageEventRecord":
        def to_bool(val: Any) -> bool:
            return str(val).strip() in ("1", "true", "True")

        r_time = None
        if data.get("reaction_time_minutes") not in (None, ""):
            try:
                r_time = float(data["reaction_time_minutes"])
            except ValueError:
                r_time = None

        return cls(
            user_id=str(data.get("user_id", "")).strip(),
            message_id=str(data.get("message_id", "")).strip(),
            message_opened=to_bool(data.get("message_opened")),
            message_replied=to_bool(data.get("message_replied")),
            reaction_time_minutes=r_time,
            notification_dismissed=to_bool(data.get("notification_dismissed")),
            muted_after_message=to_bool(data.get("muted_after_message")),
            message_reported=to_bool(data.get("message_reported")),
            raw_data=data,
        )


@dataclass
class ImageRecord:
    """Record model for image attachment metadata (from images.csv)."""

    image_id: str
    file_path: str
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImageRecord":
        return cls(
            image_id=str(data.get("image_id", "")).strip(),
            file_path=str(data.get("file_path", "")).strip(),
            raw_data=data,
        )


@dataclass
class VoiceNoteRecord:
    """Record model for voice note metadata (from voice_notes.csv)."""

    voice_note_id: str
    file_path: str
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VoiceNoteRecord":
        return cls(
            voice_note_id=str(data.get("voice_note_id", "")).strip(),
            file_path=str(data.get("file_path", "")).strip(),
            raw_data=data,
        )


@dataclass
class DailyNotificationSummaryRecord:
    """Record model for daily notification metrics (from daily_notification_summary.csv)."""

    user_id: str
    date: str
    notifications_sent: int = 0
    notifications_dismissed: int = 0
    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DailyNotificationSummaryRecord":
        def safe_int(val: Any) -> int:
            try:
                return int(val) if val not in (None, "") else 0
            except ValueError:
                return 0

        return cls(
            user_id=str(data.get("user_id", "")).strip(),
            date=str(data.get("date", "")).strip(),
            notifications_sent=safe_int(data.get("notifications_sent")),
            notifications_dismissed=safe_int(data.get("notifications_dismissed")),
            raw_data=data,
        )
