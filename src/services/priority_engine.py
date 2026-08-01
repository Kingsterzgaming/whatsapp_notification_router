"""Message Priority Engine computing priority score across urgency, relevance, trust, and fatigue metrics."""

from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult
from src.utils.logger import get_logger

logger = get_logger("PriorityEngine")


class PriorityEngine(BaseService):
    """Engine computing unified numerical message priority score (0.0 to 1.0)."""

    def __init__(self):
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize priority engine resources."""
        self._is_initialized = True
        logger.info("PriorityEngine initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "PriorityEngine",
            "initialized": self._is_initialized,
        }

    def compute_priority(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
        risk: RiskAssessmentResult,
    ) -> float:
        """Compute holistic message priority score (0.0 = low priority, 1.0 = top priority)."""
        if not self._is_initialized:
            self.initialize()

        # 1. Base Semantic Urgency & Payment/Event intent
        urgency = semantic.urgency_score
        payment = semantic.payment_score
        event = semantic.event_score
        scam = semantic.scam_score

        # 2. Personal & Context Importance from Reasoning Object
        personal_imp = reasoning.scores.personal_relevance_score
        expected_eng = reasoning.scores.expected_engagement
        fatigue = reasoning.scores.notification_fatigue
        evidence_score = reasoning.scores.historical_relevance

        # Group & Business weights
        grp_imp = reasoning.scores.group_importance_score
        biz_trust = reasoning.business_analysis.trust_score if reasoning.business_analysis else 0.5

        # Mention & Admin Boost
        mention_boost = 0.25 if (reasoning.group_analysis and reasoning.group_analysis.has_user_mention) else 0.0
        admin_boost = 0.15 if (reasoning.group_analysis and reasoning.group_analysis.is_admin) else 0.0

        # Weighted combination formula
        priority = (
            (urgency * 0.25)
            + (personal_imp * 0.20)
            + (payment * 0.15)
            + (expected_eng * 0.15)
            + (grp_imp * 0.10)
            + (biz_trust * 0.10)
            + (evidence_score * 0.05)
            + mention_boost
            + admin_boost
        )

        # Apply fatigue penalty
        priority -= (fatigue * 0.15)

        # High risk scam alert boost or spam penalty
        if risk.scam_score > 0.4:
            # High scam risk requires immediate attention/alerting or muting
            priority += 0.20
        elif risk.risk_score > 0.5:
            priority -= 0.30

        # Direct 1-on-1 personal message boost
        if context.message.conversation_type == "direct":
            priority += 0.10

        # Clamping score to [0.0, 1.0]
        return max(0.0, min(1.0, priority))
