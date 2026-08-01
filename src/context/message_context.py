"""Unified context object encapsulating all relevant dataset relationships for an incoming message."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from src.models.records import (
    MessageRecord,
    UserRecord,
    GroupRecord,
    GroupMemberRecord,
    BusinessAccountRecord,
    UserBusinessHistoryRecord,
    MessageHistoryRecord,
    MessageEventRecord,
    DailyNotificationSummaryRecord,
)


@dataclass
class MessageContext:
    """Unified context container providing full 360-degree context for an incoming message."""

    # Incoming target message
    message: MessageRecord

    # Receiver details
    receiver: Optional[UserRecord] = None

    # Sender details (for personal or group messages)
    sender: Optional[UserRecord] = None

    # Group details & member roles
    group: Optional[GroupRecord] = None
    receiver_group_member: Optional[GroupMemberRecord] = None
    sender_group_member: Optional[GroupMemberRecord] = None

    # Business details & history
    business: Optional[BusinessAccountRecord] = None
    user_business_history: Optional[UserBusinessHistoryRecord] = None

    # Media attachment details & physical status
    media_info: Optional[Dict[str, Any]] = None

    # Historical interaction records
    conversation_history: List[MessageHistoryRecord] = field(default_factory=list)
    user_events_history: List[MessageEventRecord] = field(default_factory=list)
    receiver_daily_summaries: List[DailyNotificationSummaryRecord] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert the entire context object into a clean JSON-serializable dictionary."""
        return {
            "message": {
                "message_id": self.message.message_id,
                "user_id": self.message.user_id,
                "conversation_type": self.message.conversation_type,
                "group_id": self.message.group_id,
                "business_id": self.message.business_id,
                "sender_user_id": self.message.sender_user_id,
                "created_at": self.message.created_at,
                "message_text": self.message.message_text,
                "media_type": self.message.media_type,
                "media_id": self.message.media_id,
                "forwarded_count": self.message.forwarded_count,
            },
            "receiver": {
                "user_id": self.receiver.user_id,
                "do_not_disturb_window": self.receiver.do_not_disturb_window,
                "messages_opened_30d": self.receiver.messages_opened_30d,
                "messages_replied_30d": self.receiver.messages_replied_30d,
                "notifications_dismissed_30d": self.receiver.notifications_dismissed_30d,
                "messages_reported_30d": self.receiver.messages_reported_30d,
            }
            if self.receiver
            else None,
            "sender": {
                "user_id": self.sender.user_id,
                "messages_opened_30d": self.sender.messages_opened_30d,
                "messages_replied_30d": self.sender.messages_replied_30d,
            }
            if self.sender
            else None,
            "group": {
                "group_id": self.group.group_id,
                "group_name": self.group.group_name,
                "group_type": self.group.group_type,
                "member_count": self.group.member_count,
                "admin_count": self.group.admin_count,
                "created_at": self.group.created_at,
                "messages_30d": self.group.messages_30d,
            }
            if self.group
            else None,
            "receiver_group_member": {
                "role": self.receiver_group_member.role,
                "joined_at": self.receiver_group_member.joined_at,
                "group_muted_by_user": self.receiver_group_member.group_muted_by_user,
                "notifications_dismissed_30d": self.receiver_group_member.notifications_dismissed_30d,
            }
            if self.receiver_group_member
            else None,
            "sender_group_member": {
                "role": self.sender_group_member.role,
                "joined_at": self.sender_group_member.joined_at,
                "messages_sent_30d": self.sender_group_member.messages_sent_30d,
            }
            if self.sender_group_member
            else None,
            "business": {
                "business_id": self.business.business_id,
                "display_name": self.business.display_name,
                "brand_name": self.business.brand_name,
                "category": self.business.category,
                "verified": self.business.verified,
                "official_domain": self.business.official_domain,
                "domain_used_by_sender": self.business.domain_used_by_sender,
                "account_age_days": self.business.account_age_days,
                "user_reports_30d": self.business.user_reports_30d,
            }
            if self.business
            else None,
            "user_business_history": {
                "why_user_knows_account": self.user_business_history.why_user_knows_account,
                "allows_promotions": self.user_business_history.allows_promotions,
                "promotions_opted_out_at": self.user_business_history.promotions_opted_out_at,
                "activity_count_180d": self.user_business_history.activity_count_180d,
                "messages_opened_30d": self.user_business_history.messages_opened_30d,
                "messages_dismissed_30d": self.user_business_history.messages_dismissed_30d,
                "messages_replied_30d": self.user_business_history.messages_replied_30d,
            }
            if self.user_business_history
            else None,
            "media_info": self.media_info,
            "conversation_history_count": len(self.conversation_history),
            "historical_messages": [
                {
                    "message_id": m.message_id,
                    "created_at": m.created_at,
                    "message_text": m.message_text,
                    "conversation_type": m.conversation_type,
                }
                for m in self.conversation_history
            ],
            "user_events_history": [
                {
                    "message_id": e.message_id,
                    "message_opened": e.message_opened,
                    "message_replied": e.message_replied,
                    "notification_dismissed": e.notification_dismissed,
                    "reaction_time_minutes": e.reaction_time_minutes,
                }
                for e in self.user_events_history
            ],
            "receiver_daily_summaries": [
                {
                    "date": s.date,
                    "notifications_sent": s.notifications_sent,
                    "notifications_dismissed": s.notifications_dismissed,
                }
                for s in self.receiver_daily_summaries
            ],
        }

    def format_summary_text(self) -> str:
        """Format a human-readable and LLM-friendly text representation of the message context."""
        lines = [
            f"=== MESSAGE CONTEXT [{self.message.message_id}] ===",
            f"Created At: {self.message.created_at}",
            f"Type: {self.message.conversation_type}",
            f"Receiver User ID: {self.message.user_id}",
            f"Message Text: {self.message.message_text}",
        ]

        if self.receiver:
            lines.append(
                f"Receiver Profile: DND Window={self.receiver.do_not_disturb_window or 'None'}, "
                f"Opened(30d)={self.receiver.messages_opened_30d}, "
                f"Dismissed(30d)={self.receiver.notifications_dismissed_30d}, "
                f"Reported(30d)={self.receiver.messages_reported_30d}"
            )

        if self.group:
            lines.append(
                f"Group Info: Name='{self.group.group_name}', Type={self.group.group_type}, "
                f"Members={self.group.member_count}, Admins={self.group.admin_count}"
            )
            if self.sender_group_member:
                lines.append(f"Sender Role in Group: {self.sender_group_member.role}")
            if self.receiver_group_member:
                lines.append(
                    f"Receiver Group Status: Role={self.receiver_group_member.role}, "
                    f"Muted={self.receiver_group_member.group_muted_by_user}"
                )

        if self.business:
            lines.append(
                f"Business Info: Name='{self.business.display_name}', Category={self.business.category}, "
                f"Verified={self.business.verified}, Official Domain='{self.business.official_domain}', "
                f"Domain Used='{self.business.domain_used_by_sender}'"
            )
            if self.user_business_history:
                lines.append(
                    f"User Business Relation: Reason='{self.user_business_history.why_user_knows_account}', "
                    f"Allows Promo={self.user_business_history.allows_promotions}, "
                    f"180d Activity Count={self.user_business_history.activity_count_180d}"
                )

        if self.media_info:
            lines.append(
                f"Media Attachment: Type={self.media_info.get('media_type')}, "
                f"Path={self.media_info.get('file_path')}, File Exists={self.media_info.get('exists')}"
            )

        lines.append(f"Relevant Historical Messages Found: {len(self.conversation_history)}")
        return "\n".join(lines)
