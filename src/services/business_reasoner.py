"""Business Trust Engine evaluating account verification, domain matching, user relationships, and trust scores."""

from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.models.records import BusinessAccountRecord, UserBusinessHistoryRecord
from src.models.personalized_reasoning import BusinessAnalysisResult
from src.context.message_context import MessageContext
from src.cache.profile_cache import ProfileCache
from src.utils.logger import get_logger

logger = get_logger("BusinessReasoner")


class BusinessReasoner(BaseService):
    """Engine computing business trust scores, relationship strengths, and interaction probabilities."""

    def __init__(self, profile_cache: Optional[ProfileCache] = None):
        self.profile_cache = profile_cache or ProfileCache()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize engine resources."""
        self._is_initialized = True
        logger.info("BusinessReasoner initialized.")

    def status(self) -> Dict[str, Any]:
        """Return engine operational status."""
        return {
            "service": "BusinessReasoner",
            "initialized": self._is_initialized,
            "cache_stats": self.profile_cache.stats(),
        }

    def analyze_business(
        self, context: MessageContext
    ) -> Optional[BusinessAnalysisResult]:
        """Analyze business trust and relationship for the current message context."""
        if not self._is_initialized:
            self.initialize()

        if not context or not context.business:
            return None

        biz: BusinessAccountRecord = context.business
        ubh: Optional[UserBusinessHistoryRecord] = context.user_business_history
        user_id = context.message.user_id

        # Check cache
        cache_key = f"{biz.business_id}:{user_id}"
        cached = self.profile_cache.get_business_analysis(cache_key)
        if cached:
            return cached

        result = self.compute_business_trust(business=biz, history=ubh, context=context)

        self.profile_cache.put_business_analysis(cache_key, result)
        return result

    def compute_business_trust(
        self,
        business: BusinessAccountRecord,
        history: Optional[UserBusinessHistoryRecord] = None,
        context: Optional[MessageContext] = None,
    ) -> BusinessAnalysisResult:
        """Compute trust score, relationship strength, and interaction probability."""
        # 1. Domain Match Evaluation
        off_domain = (business.official_domain or "").strip().lower()
        sender_domain = (business.domain_used_by_sender or "").strip().lower()

        domain_match = False
        if off_domain and sender_domain:
            domain_match = (off_domain == sender_domain) or off_domain.endswith(sender_domain) or sender_domain.endswith(off_domain)
        elif not off_domain and not sender_domain:
            domain_match = True  # Neutral if no domains listed

        # 2. Trust Score Computation
        trust_base = 0.5

        if business.verified:
            trust_base += 0.35
        else:
            trust_base -= 0.15

        if domain_match:
            trust_base += 0.20
        else:
            trust_base -= 0.35  # Mismatched domain is suspicious

        # Account age factor
        if business.account_age_days > 365:
            trust_base += 0.15
        elif business.account_age_days < 30:
            trust_base -= 0.20

        # Reports penalty
        if business.user_reports_30d > 10:
            trust_base -= 0.40
        elif business.user_reports_30d > 0:
            trust_base -= 0.15

        trust_score = max(0.0, min(1.0, trust_base))

        # 3. Relationship Strength
        rel_strength = 0.1
        why_knows = history.why_user_knows_account if history else None
        allows_promo = history.allows_promotions if history else True
        promo_opt_out_at = history.promotions_opted_out_at if history else None

        if history:
            if history.activity_count_180d > 10:
                rel_strength += 0.35
            elif history.activity_count_180d > 0:
                rel_strength += 0.20

            if why_knows in ("order", "booking", "account", "transaction", "customer_service"):
                rel_strength += 0.30
            elif why_knows in ("newsletter", "opt_in"):
                rel_strength += 0.15

            if history.messages_replied_30d > 0:
                rel_strength += 0.25

            if not allows_promo or promo_opt_out_at:
                rel_strength -= 0.30

        relationship_strength = max(0.0, min(1.0, rel_strength))

        # 4. Interaction Probability
        interaction_prob = (relationship_strength * 0.6) + (trust_score * 0.4)
        if history and history.messages_opened_30d > 0:
            opened_rate = history.messages_opened_30d / max(1, history.messages_opened_30d + history.messages_dismissed_30d)
            interaction_prob = (interaction_prob * 0.5) + (opened_rate * 0.5)

        # 5. Overall Business Importance Score
        importance_score = (trust_score * 0.3) + (relationship_strength * 0.4) + (interaction_prob * 0.3)
        if not allows_promo and (context and context.message and "promo" in (context.message.message_text or "").lower()):
            importance_score *= 0.2

        return BusinessAnalysisResult(
            business_id=business.business_id,
            display_name=business.display_name,
            brand_name=business.brand_name,
            category=business.category,
            verified=business.verified,
            official_domain=business.official_domain,
            domain_used_by_sender=business.domain_used_by_sender,
            domain_match=domain_match,
            account_age_days=business.account_age_days,
            user_reports_30d=business.user_reports_30d,
            why_user_knows_account=why_knows,
            allows_promotions=allows_promo,
            promotions_opted_out_at=promo_opt_out_at,
            trust_score=trust_score,
            relationship_strength=relationship_strength,
            interaction_probability=interaction_prob,
            business_importance_score=importance_score,
        )
