"""User Profile Engine computing behavioral, engagement, and fatigue profiles for users."""

from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple

from src.services.base import BaseService
from src.models.records import UserRecord
from src.models.personalized_reasoning import UserProfileResult
from src.context.message_context import MessageContext
from src.cache.profile_cache import ProfileCache
from src.utils.logger import get_logger

logger = get_logger("UserProfileEngine")


class UserProfileEngine(BaseService):
    """Engine responsible for aggregating and computing structured User Profiles."""

    def __init__(self, profile_cache: Optional[ProfileCache] = None):
        self.profile_cache = profile_cache or ProfileCache()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize engine resources."""
        self._is_initialized = True
        logger.info("UserProfileEngine initialized.")

    def status(self) -> Dict[str, Any]:
        """Return engine operational status."""
        return {
            "service": "UserProfileEngine",
            "initialized": self._is_initialized,
            "cache_stats": self.profile_cache.stats(),
        }

    def get_profile(
        self, user_id: str, context: Optional[MessageContext] = None
    ) -> UserProfileResult:
        """Retrieve or compute a structured UserProfileResult for the specified user_id."""
        if not self._is_initialized:
            self.initialize()

        # Check cache first
        cached = self.profile_cache.get_user_profile(user_id)
        if cached:
            # If context provides timestamp, update in_dnd_window status
            if context and context.message.created_at:
                cached.in_dnd_window = self._check_in_dnd(
                    cached.do_not_disturb_window, context.message.created_at
                )
            return cached

        # Build profile from context if present or build default fallback profile
        user_rec = context.receiver if (context and context.receiver and context.receiver.user_id == user_id) else None

        profile = self.compute_profile(user_id=user_id, user_record=user_rec, context=context)

        # Put in cache
        self.profile_cache.put_user_profile(user_id, profile)
        return profile

    def compute_profile(
        self,
        user_id: str,
        user_record: Optional[UserRecord] = None,
        context: Optional[MessageContext] = None,
    ) -> UserProfileResult:
        """Compute user behavior rates, DND status, active/quiet hours, and fatigue index."""
        if not user_record:
            logger.warning(f"UserRecord missing for user_id '{user_id}'. Returning default profile.")
            return UserProfileResult(
                user_id=user_id,
                active_hours=list(range(8, 22)),
                quiet_hours=[22, 23, 0, 1, 2, 3, 4, 5, 6, 7],
            )

        opened = user_record.messages_opened_30d
        replied = user_record.messages_replied_30d
        dismissed = user_record.notifications_dismissed_30d
        reported = user_record.messages_reported_30d

        total_received = max(1, opened + dismissed)

        open_rate = min(1.0, opened / total_received)
        reply_rate = min(1.0, replied / max(1, opened))
        dismissal_rate = min(1.0, dismissed / total_received)
        report_rate = min(1.0, reported / max(1, total_received))

        # Engagement score combination
        engagement_score = max(0.0, min(1.0, (open_rate * 0.4 + reply_rate * 0.6) - (dismissal_rate * 0.3 + report_rate * 0.5)))

        # DND Window & Active/Quiet hours
        dnd_str = user_record.do_not_disturb_window
        in_dnd = False
        quiet_hours, active_hours = self._parse_dnd_hours(dnd_str)

        if context and context.message.created_at:
            in_dnd = self._check_in_dnd(dnd_str, context.message.created_at)

        # Notification Fatigue Index calculation
        fatigue_index = self._calculate_fatigue_index(dismissal_rate, context)

        # Preferred and Ignored conversations
        preferred_convs, ignored_convs = self._identify_conversation_preferences(context)

        # Business interaction summary
        biz_summary = {}
        if context and context.user_business_history:
            ubh = context.user_business_history
            biz_summary = {
                "business_id": ubh.business_id,
                "why_knows": ubh.why_user_knows_account,
                "allows_promotions": ubh.allows_promotions,
                "activity_count_180d": ubh.activity_count_180d,
                "opened_30d": ubh.messages_opened_30d,
                "dismissed_30d": ubh.messages_dismissed_30d,
                "replied_30d": ubh.messages_replied_30d,
            }

        return UserProfileResult(
            user_id=user_id,
            messages_opened_30d=opened,
            messages_replied_30d=replied,
            notifications_dismissed_30d=dismissed,
            messages_reported_30d=reported,
            open_rate=open_rate,
            reply_rate=reply_rate,
            dismissal_rate=dismissal_rate,
            report_rate=report_rate,
            engagement_score=engagement_score,
            do_not_disturb_window=dnd_str,
            in_dnd_window=in_dnd,
            active_hours=active_hours,
            quiet_hours=quiet_hours,
            notification_fatigue_index=fatigue_index,
            preferred_conversations=preferred_convs,
            ignored_conversations=ignored_convs,
            business_interaction_summary=biz_summary,
        )

    def _parse_dnd_hours(self, dnd_str: Optional[str]) -> Tuple[List[int], List[int]]:
        """Parse 'HH:MM-HH:MM' string into lists of quiet and active hours."""
        if not dnd_str or "-" not in dnd_str:
            quiet = [23, 0, 1, 2, 3, 4, 5, 6]
            active = [h for h in range(24) if h not in quiet]
            return quiet, active

        try:
            start_part, end_part = dnd_str.split("-")
            start_h = int(start_part.strip().split(":")[0])
            end_h = int(end_part.strip().split(":")[0])

            quiet = []
            if start_h <= end_h:
                quiet = list(range(start_h, end_h))
            else:
                quiet = list(range(start_h, 24)) + list(range(0, end_h))

            active = [h for h in range(24) if h not in quiet]
            return quiet, active
        except Exception:
            quiet = [23, 0, 1, 2, 3, 4, 5, 6]
            active = [h for h in range(24) if h not in quiet]
            return quiet, active

    def _check_in_dnd(self, dnd_str: Optional[str], created_at_str: str) -> bool:
        """Check if message timestamp falls within the user's DND window."""
        if not dnd_str or "-" not in dnd_str:
            return False

        try:
            # Parse created_at hour
            dt = None
            for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
                try:
                    dt = datetime.strptime(created_at_str[:19], fmt)
                    break
                except ValueError:
                    pass

            if not dt:
                return False

            hour = dt.hour
            quiet_hours, _ = self._parse_dnd_hours(dnd_str)
            return hour in quiet_hours
        except Exception:
            return False

    def _calculate_fatigue_index(
        self, dismissal_rate: float, context: Optional[MessageContext]
    ) -> float:
        """Calculate notification fatigue index (0.0 = low fatigue, 1.0 = extreme fatigue)."""
        if not context or not context.receiver_daily_summaries:
            return min(1.0, dismissal_rate * 0.8)

        total_sent = sum(s.notifications_sent for s in context.receiver_daily_summaries[-7:])
        total_dismissed = sum(s.notifications_dismissed for s in context.receiver_daily_summaries[-7:])

        daily_dismissal_rate = (total_dismissed / max(1, total_sent)) if total_sent > 0 else dismissal_rate
        volume_factor = min(1.0, total_sent / 150.0)

        fatigue = (daily_dismissal_rate * 0.6) + (volume_factor * 0.4)
        return max(0.0, min(1.0, fatigue))

    def _identify_conversation_preferences(
        self, context: Optional[MessageContext]
    ) -> Tuple[List[str], List[str]]:
        """Identify preferred vs ignored conversation IDs based on membership and business history."""
        preferred = []
        ignored = []

        if not context:
            return preferred, ignored

        # Check group member stats
        if context.receiver_group_member:
            gm = context.receiver_group_member
            if gm.group_muted_by_user or gm.notifications_dismissed_30d > (gm.messages_read_30d * 2):
                ignored.append(f"group:{gm.group_id}")
            elif gm.messages_read_30d > 10 or gm.replies_sent_30d > 2 or gm.role in ("admin", "creator"):
                preferred.append(f"group:{gm.group_id}")

        # Check business history
        if context.user_business_history:
            ubh = context.user_business_history
            if not ubh.allows_promotions or ubh.messages_dismissed_30d > (ubh.messages_opened_30d * 2):
                ignored.append(f"business:{ubh.business_id}")
            elif ubh.messages_opened_30d > 5 or ubh.messages_replied_30d > 0:
                preferred.append(f"business:{ubh.business_id}")

        return preferred, ignored
