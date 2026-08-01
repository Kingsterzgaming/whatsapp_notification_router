"""Rule-based personalization strategy evaluating explicit constraints, DND windows, and admin roles."""

from typing import List, Optional

from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import (
    UserProfileResult,
    GroupAnalysisResult,
    BusinessAnalysisResult,
    EvidenceResult,
)
from src.services.strategies.base_strategy import (
    BasePersonalizationStrategy,
    StrategyEvaluationResult,
)


class RuleBasedStrategy(BasePersonalizationStrategy):
    """Evaluates rule-based heuristic constraints (DND, muted, scam alert, admin, opt-out)."""

    @property
    def strategy_name(self) -> str:
        return "rule_based"

    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        user_profile: UserProfileResult,
        group_res: Optional[GroupAnalysisResult] = None,
        biz_res: Optional[BusinessAnalysisResult] = None,
        evidence_res: Optional[EvidenceResult] = None,
    ) -> StrategyEvaluationResult:
        score = 0.5
        relevance = 0.5
        reasons: List[str] = []

        # 1. DND Check
        if user_profile.in_dnd_window:
            score -= 0.25
            reasons.append("User is currently in Do Not Disturb (DND) window.")

        # 2. Scam & Spam Rules
        if semantic.scam_score > 0.4:
            score += 0.35  # High importance to alert user of scam attempt
            reasons.append(f"High scam risk detected (score: {semantic.scam_score:.2f}).")
        elif semantic.spam_score > 0.5:
            score -= 0.30
            reasons.append(f"Spam indicators present (score: {semantic.spam_score:.2f}).")

        # 3. Urgency & Payment Rules
        if semantic.urgency_score > 0.6:
            score += 0.25
            reasons.append(f"High urgency semantic intent (urgency: {semantic.urgency_score:.2f}).")
        if semantic.payment_score > 0.5:
            score += 0.20
            reasons.append("Payment transaction or request detected.")

        # 4. Group Rules
        if group_res:
            if group_res.group_muted_by_user:
                score -= 0.35
                reasons.append("Group is muted by user.")
            if group_res.is_admin:
                score += 0.20
                reasons.append("User holds admin/creator role in group.")
            if group_res.has_user_mention:
                score += 0.30
                reasons.append("Direct user mention found in group message.")

        # 5. Business Rules
        if biz_res:
            if not biz_res.allows_promotions and semantic.promotion_score > 0.4:
                score -= 0.40
                reasons.append("User has opted out of business promotions.")
            if not biz_res.domain_match and not biz_res.verified:
                score -= 0.20
                reasons.append("Unverified business with domain mismatch.")

        final_score = max(0.0, min(1.0, score))
        final_relevance = max(0.0, min(1.0, relevance + (final_score - 0.5) * 0.5))

        return StrategyEvaluationResult(
            strategy_name=self.strategy_name,
            importance_score=final_score,
            relevance_score=final_relevance,
            reasons=reasons,
        )
