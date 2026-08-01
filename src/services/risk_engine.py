"""Safety Engine evaluating spam, scam, fraud, phishing, domain mismatch, and suspicious links."""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.utils.logger import get_logger

logger = get_logger("RiskEngine")


@dataclass
class RiskAssessmentResult:
    """Output container for Safety / Risk Engine evaluation."""

    risk_score: float = 0.0
    spam_score: float = 0.0
    scam_score: float = 0.0
    is_high_risk: bool = False
    risk_factors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Serialize RiskAssessmentResult to clean dictionary."""
        return {
            "risk_score": round(self.risk_score, 4),
            "spam_score": round(self.spam_score, 4),
            "scam_score": round(self.scam_score, 4),
            "is_high_risk": self.is_high_risk,
            "risk_factors": self.risk_factors,
        }


class RiskEngine(BaseService):
    """Safety Engine assessing security risks, spam, scam, and phishing threats."""

    def __init__(self):
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize risk engine resources."""
        self._is_initialized = True
        logger.info("RiskEngine initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "RiskEngine",
            "initialized": self._is_initialized,
        }

    def evaluate_risk(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: Optional[PersonalizedReasoningObject] = None,
    ) -> RiskAssessmentResult:
        """Evaluate multi-factor security and safety risks for an incoming message."""
        if not self._is_initialized:
            self.initialize()

        risk_factors: List[str] = []
        base_spam = semantic.spam_score
        base_scam = semantic.scam_score

        # Start with max base semantic threat score
        composite_risk = max(base_spam, base_scam)

        if base_scam > 0.4:
            risk_factors.append(f"High semantic scam indicator ({base_scam:.2f})")
        if base_spam > 0.4:
            risk_factors.append(f"High semantic spam indicator ({base_spam:.2f})")

        # 1. Mass Forwarding Penalty
        msg = context.message
        if msg.forwarded_count and msg.forwarded_count > 5:
            composite_risk += 0.20
            risk_factors.append(f"Mass forwarded message (count: {msg.forwarded_count})")
        elif (msg.forwarded_count and msg.forwarded_count > 0) or getattr(msg, "is_forwarded", False):
            composite_risk += 0.05

        # 2. Business Trust & Domain Mismatch Check
        if reasoning and reasoning.business_analysis:
            biz_res = reasoning.business_analysis
            if not biz_res.domain_match:
                composite_risk += 0.30
                risk_factors.append(f"Official domain '{biz_res.official_domain}' does not match sender domain '{biz_res.domain_used_by_sender}'")
            if not biz_res.verified:
                composite_risk += 0.10
                risk_factors.append("Unverified business account")
            if biz_res.user_reports_30d > 0:
                composite_risk += 0.25
                risk_factors.append(f"Sender has {biz_res.user_reports_30d} recent user report(s)")

        # 3. Suspicious Keywords / Links / Fake Payments
        text = (msg.message_text or "").lower()
        suspicious_keywords = (
            "verify account", "bank transfer", "claim prize", "lottery winner",
            "urgent action required", "password reset", "unauthorized login",
            "send money immediately", "crypto gift", "bit.ly", "tinyurl", "free gift card"
        )
        matched_kw = [kw for kw in suspicious_keywords if kw in text]
        if matched_kw:
            composite_risk += 0.25
            risk_factors.append(f"Suspicious phish/scam keywords detected: {', '.join(matched_kw[:3])}")

        # Final score clamping
        final_risk = max(0.0, min(1.0, composite_risk))
        is_high_risk = final_risk >= 0.50 or base_scam >= 0.50

        return RiskAssessmentResult(
            risk_score=final_risk,
            spam_score=base_spam,
            scam_score=base_scam,
            is_high_risk=is_high_risk,
            risk_factors=risk_factors,
        )
