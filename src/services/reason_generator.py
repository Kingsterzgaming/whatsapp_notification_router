"""Reason Generator producing concise, clear, human-readable explanations for routing decisions."""

from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult
from src.utils.logger import get_logger

logger = get_logger("ReasonGenerator")


class ReasonGenerator(BaseService):
    """Generator producing concise deterministic user-facing decision explanations."""

    def __init__(self):
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize generator resources."""
        self._is_initialized = True
        logger.info("ReasonGenerator initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "ReasonGenerator",
            "initialized": self._is_initialized,
        }

    def generate_reason(
        self,
        action: str,
        message_type: str,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
        risk: RiskAssessmentResult,
    ) -> str:
        """Generate concise, deterministic human-readable decision reason."""
        if not self._is_initialized:
            self.initialize()

        # 1. Threat / Security Mute / Notify Reasons
        if risk.is_high_risk or message_type == "scam":
            if risk.risk_factors:
                return f"Likely phishing/scam attempt ({risk.risk_factors[0]})."
            return "Likely phishing or fraudulent message attempt."

        if message_type == "spam" or risk.spam_score > 0.5:
            return "High spam likelihood filtered based on text patterns."

        # 2. DND / Quiet Hours Mute or Digest Reasons
        if reasoning.user_profile.in_dnd_window and action != "notify":
            return f"Non-urgent {message_type} received during active Do Not Disturb window."

        # 3. Group Mention / Admin / Muted Group Reasons
        if reasoning.group_analysis:
            grp = reasoning.group_analysis
            if grp.group_muted_by_user and action == "mute":
                return f"Group '{grp.group_name}' is muted by user."
            if grp.has_user_mention and action == "notify":
                return f"Direct user mention in '{grp.group_name}' group."
            if grp.is_admin and action == "notify":
                return f"High-priority message in admin group '{grp.group_name}'."

        # 4. Business Opt-out / Promotion Reasons
        if reasoning.business_analysis:
            biz = reasoning.business_analysis
            if not biz.allows_promotions and message_type == "promotion":
                return f"Promotional message muted per user opt-out preference for {biz.display_name}."
            if biz.trust_score > 0.7 and message_type == "payment":
                return f"Trusted transaction or payment alert from {biz.display_name}."

        # 5. Intent Specific High Priority Reasons
        if message_type == "urgent":
            return "High semantic urgency requiring immediate user attention."
        if message_type == "payment":
            return "Financial transaction or payment reminder."
        if message_type == "event":
            return "Calendar invitation or scheduled event update."
        if message_type == "promotion" and action == "digest":
            return "Promotional update aggregated into digest to reduce notification fatigue."
        if message_type == "business_update" and action == "notify":
            return "Important transactional update from official business account."

        # 6. Default Fallback Reasons per Action
        if action == "notify":
            return "High personal relevance and expected user engagement."
        if action == "digest":
            return "Low urgency informational update routed to daily digest."
        
        return "Low priority message muted to minimize user distraction."
