"""Confidence Engine calculating explainable confidence scores for routing decisions."""

from typing import Dict, Any, List, Optional

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult
from src.utils.logger import get_logger

logger = get_logger("ConfidenceEngine")


class ConfidenceEngine(BaseService):
    """Engine computing unified decision confidence (0.0 to 1.0)."""

    def __init__(self):
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize confidence engine resources."""
        self._is_initialized = True
        logger.info("ConfidenceEngine initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "ConfidenceEngine",
            "initialized": self._is_initialized,
        }

    def compute_confidence(
        self,
        strategy_decisions: Dict[str, str],
        final_action: str,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
        risk: RiskAssessmentResult,
    ) -> float:
        """Compute holistic decision confidence score."""
        if not self._is_initialized:
            self.initialize()

        # 1. Strategy Agreement Ratio (0.0 to 1.0)
        total_strats = max(1, len(strategy_decisions))
        matching_strats = sum(1 for act in strategy_decisions.values() if act == final_action)
        agreement_ratio = matching_strats / total_strats

        # 2. Semantic Understanding Certainty
        semantic_confidence = semantic.confidence

        # 3. Evidence Strength
        evidence_score = reasoning.evidence.evidence_score

        # 4. Risk / Security Certainty
        risk_certainty = max(risk.scam_score, risk.spam_score, 1.0 - risk.risk_score)

        # 5. Domain / Business Verification Certainty
        biz_certainty = 0.8 if (reasoning.business_analysis and reasoning.business_analysis.domain_match) else 0.5

        # Weighted confidence calculation
        confidence = (
            (agreement_ratio * 0.40)
            + (semantic_confidence * 0.25)
            + (risk_certainty * 0.15)
            + (evidence_score * 0.10)
            + (biz_certainty * 0.10)
        )

        return max(0.0, min(1.0, confidence))
