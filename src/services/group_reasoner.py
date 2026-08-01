"""Group Importance Engine analyzing group metadata, member roles, and engagement signals."""

from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.models.records import GroupRecord, GroupMemberRecord
from src.models.personalized_reasoning import GroupAnalysisResult
from src.context.message_context import MessageContext
from src.cache.profile_cache import ProfileCache
from src.utils.logger import get_logger

logger = get_logger("GroupReasoner")


class GroupReasoner(BaseService):
    """Engine computing group relevance and user importance scores for group messages."""

    def __init__(self, profile_cache: Optional[ProfileCache] = None):
        self.profile_cache = profile_cache or ProfileCache()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize engine resources."""
        self._is_initialized = True
        logger.info("GroupReasoner initialized.")

    def status(self) -> Dict[str, Any]:
        """Return engine operational status."""
        return {
            "service": "GroupReasoner",
            "initialized": self._is_initialized,
            "cache_stats": self.profile_cache.stats(),
        }

    def analyze_group(
        self, context: MessageContext
    ) -> Optional[GroupAnalysisResult]:
        """Analyze group importance for the current message context."""
        if not self._is_initialized:
            self.initialize()

        if not context or not context.group:
            return None

        group: GroupRecord = context.group
        gm: Optional[GroupMemberRecord] = context.receiver_group_member
        user_id = context.message.user_id

        # Check cache
        cache_key = f"{group.group_id}:{user_id}"
        cached = self.profile_cache.get_group_analysis(cache_key)
        if cached:
            # Re-check mention in current message text
            cached.has_user_mention = self._check_mention(context)
            return cached

        result = self.compute_group_importance(group=group, member_record=gm, context=context)

        self.profile_cache.put_group_analysis(cache_key, result)
        return result

    def compute_group_importance(
        self,
        group: GroupRecord,
        member_record: Optional[GroupMemberRecord] = None,
        context: Optional[MessageContext] = None,
    ) -> GroupAnalysisResult:
        """Compute detailed group metrics and aggregate group_importance_score."""
        role = member_record.role if member_record else "member"
        is_admin = role in ("admin", "creator", "owner")
        muted = member_record.group_muted_by_user if member_record else False

        read_freq = (member_record.messages_read_30d / max(1, group.messages_30d)) if member_record and group.messages_30d > 0 else 0.0
        reply_freq = (member_record.replies_sent_30d / max(1, member_record.messages_read_30d)) if member_record and member_record.messages_read_30d > 0 else 0.0
        dismiss_freq = (member_record.notifications_dismissed_30d / max(1, group.messages_30d)) if member_record and group.messages_30d > 0 else 0.0

        has_mention = self._check_mention(context) if context else False
        has_pinned = self._check_pinned(context) if context else False

        recent_activity = min(1.0, group.messages_30d / 500.0)

        # Base importance calculation
        base_score = 0.5

        if is_admin:
            base_score += 0.25
        if muted:
            base_score -= 0.35

        if has_mention:
            base_score += 0.30
        if has_pinned:
            base_score += 0.20

        base_score += (read_freq * 0.2) + (reply_freq * 0.25) - (dismiss_freq * 0.2)

        # Group type adjustments
        if group.group_type == "announcement":
            base_score += 0.15
        elif group.group_type == "family":
            base_score += 0.20
        elif group.group_type == "work":
            base_score += 0.25

        importance_score = max(0.0, min(1.0, base_score))

        return GroupAnalysisResult(
            group_id=group.group_id,
            group_name=group.group_name,
            group_type=group.group_type,
            member_count=group.member_count,
            admin_count=group.admin_count,
            user_role=role,
            is_admin=is_admin,
            group_muted_by_user=muted,
            read_frequency=read_freq,
            reply_frequency=reply_freq,
            dismiss_frequency=dismiss_freq,
            has_user_mention=has_mention,
            has_pinned_message=has_pinned,
            recent_activity_level=recent_activity,
            group_importance_score=importance_score,
        )

    def _check_mention(self, context: MessageContext) -> bool:
        """Check if message text contains a direct mention or user reference."""
        if not context or not context.message or not context.message.message_text:
            return False

        text = context.message.message_text.lower()
        if "@all" in text or "@everyone" in text:
            return True

        if context.receiver and context.receiver.user_id:
            user_id = context.receiver.user_id.lower()
            if f"@{user_id}" in text or user_id in text:
                return True

        return False

    def _check_pinned(self, context: MessageContext) -> bool:
        """Check if message is flagged as a pinned announcement."""
        if not context or not context.message or not context.message.message_text:
            return False

        text = context.message.message_text.lower()
        pinned_keywords = ("pinned", "announcement", "notice", "admin alert", "important update")
        return any(kw in text for kw in pinned_keywords)
