"""Base data model interfaces for dataset representation.

These dataclass interfaces define structure contracts that will be populated and validated
once the user uploads the official competition dataset files.
"""

from abc import ABC
from dataclasses import dataclass, field
from typing import Dict, Any, Optional


class BaseModelInterface(ABC):
    """Abstract base model interface for dataset entities."""

    def to_dict(self) -> Dict[str, Any]:
        """Convert record instance to dictionary representation."""
        if hasattr(self, "__dataclass_fields__"):
            from dataclasses import asdict
            return asdict(self)
        return self.__dict__

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaseModelInterface":
        """Instantiate record model from dictionary data."""
        raise NotImplementedError("from_dict must be implemented by concrete subclass.")


@dataclass
class MessageRecord(BaseModelInterface):
    """Placeholder interface for records from messages.csv or sample_messages.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageRecord":
        return cls(raw_data=data)


@dataclass
class UserRecord(BaseModelInterface):
    """Placeholder interface for records from users.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserRecord":
        return cls(raw_data=data)


@dataclass
class GroupRecord(BaseModelInterface):
    """Placeholder interface for records from groups.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GroupRecord":
        return cls(raw_data=data)


@dataclass
class GroupMemberRecord(BaseModelInterface):
    """Placeholder interface for records from group_members.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GroupMemberRecord":
        return cls(raw_data=data)


@dataclass
class BusinessAccountRecord(BaseModelInterface):
    """Placeholder interface for records from business_accounts.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BusinessAccountRecord":
        return cls(raw_data=data)


@dataclass
class UserBusinessHistoryRecord(BaseModelInterface):
    """Placeholder interface for records from user_business_history.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserBusinessHistoryRecord":
        return cls(raw_data=data)


@dataclass
class MessageHistoryRecord(BaseModelInterface):
    """Placeholder interface for records from message_history.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageHistoryRecord":
        return cls(raw_data=data)


@dataclass
class MessageEventRecord(BaseModelInterface):
    """Placeholder interface for records from message_events.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MessageEventRecord":
        return cls(raw_data=data)


@dataclass
class ImageRecord(BaseModelInterface):
    """Placeholder interface for records from images.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ImageRecord":
        return cls(raw_data=data)


@dataclass
class VoiceNoteRecord(BaseModelInterface):
    """Placeholder interface for records from voice_notes.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VoiceNoteRecord":
        return cls(raw_data=data)


@dataclass
class DailyNotificationSummaryRecord(BaseModelInterface):
    """Placeholder interface for records from daily_notification_summary.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "DailyNotificationSummaryRecord":
        return cls(raw_data=data)


@dataclass
class OutputRecord(BaseModelInterface):
    """Placeholder interface for records from output.csv."""

    raw_data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "OutputRecord":
        return cls(raw_data=data)
