"""Message Type Classifier assigning exactly one categorical label to an incoming message."""

from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult
from src.utils.logger import get_logger

logger = get_logger("MessageTypeClassifier")


class MessageTypeClassifier(BaseService):
    """Classifier evaluating semantic, risk, and contextual signals to assign a single message_type."""

    ALLOWED_TYPES = (
        "personal",
        "urgent",
        "event",
        "payment",
        "business_update",
        "promotion",
        "greeting",
        "forward",
        "spam",
        "scam",
        "unknown",
    )

    def __init__(self):
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize classifier resources."""
        self._is_initialized = True
        logger.info("MessageTypeClassifier initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "MessageTypeClassifier",
            "initialized": self._is_initialized,
            "allowed_types": self.ALLOWED_TYPES,
        }

    def classify(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: Optional[PersonalizedReasoningObject] = None,
        risk: Optional[RiskAssessmentResult] = None,
    ) -> str:
        """Assign exactly one categorical message type based on strict hierarchical rule evaluation."""
        if not self._is_initialized:
            self.initialize()

        msg = context.message
        text = (msg.message_text or "").lower()

        # 1. Threat & Security Priority Classifications (Scam / Spam)
        if risk and risk.scam_score >= 0.45:
            return "scam"
        if semantic.scam_score >= 0.50:
            return "scam"

        if risk and risk.spam_score >= 0.50:
            return "spam"
        if semantic.spam_score >= 0.55:
            return "spam"

        # 2. Payment & Financial Transactions
        if semantic.payment_score >= 0.45 or any(kw in text for kw in ("paid", "payment", "invoice", "transfer", "receipt", "account balance", "billing", "otp")):
            return "payment"

        # 3. Urgency / Emergency
        if semantic.urgency_score >= 0.65 or any(kw in text for kw in ("urgent", "emergency", "asap", "immediately", "critical", "alert")):
            return "urgent"

        # 4. Events / Scheduling / Calendar
        if semantic.event_score >= 0.45 or any(kw in text for kw in ("meeting", "schedule", "event", "party", "invitation", "webinar", "zoom link", "location", "calendar")):
            return "event"

        # 5. Promotions & Marketing Offers
        if semantic.promotion_score >= 0.45 or any(kw in text for kw in ("discount", "off", "deal", "promo", "coupon", "sale", "special offer", "buy 1 get 1")):
            return "promotion"

        # 6. Mass Forward
        if (msg.forwarded_count and msg.forwarded_count > 3) or (getattr(msg, "is_forwarded", False) and msg.forwarded_count and msg.forwarded_count > 3):
            return "forward"

        # 7. Greetings / Social
        if any(kw in text for kw in ("hello", "hi", "good morning", "good evening", "happy birthday", "congrats", "congratulations", "hey")):
            return "greeting"

        # 8. Business Updates
        if msg.conversation_type == "business" or msg.business_id:
            return "business_update"

        # 9. Personal Direct or Group Conversations
        if msg.conversation_type in ("direct", "group") or msg.sender_user_id:
            return "personal"

        # 10. Fallback
        return "unknown"
