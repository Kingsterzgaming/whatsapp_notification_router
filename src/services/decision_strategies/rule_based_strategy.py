"""Rule-Based Decision Strategy enforcing hard constraints, DND windows, and security mutes."""

from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult
from src.services.decision_strategies.base_strategy import (
    BaseDecisionStrategy,
    StrategyDecisionResult,
)


class RuleBasedDecisionStrategy(BaseDecisionStrategy):
    """Evaluates strict rule hierarchy (security threat -> mute, DND/muted group -> mute/digest, mention/urgent -> notify)."""

    @property
    def strategy_name(self) -> str:
        return "rule_based"

    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
        priority_score: float,
        risk_result: RiskAssessmentResult,
    ) -> StrategyDecisionResult:
        # Rule 1: High Security Risk / Scam -> Mute immediately
        if risk_result.is_high_risk or risk_result.scam_score >= 0.45:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="mute",
                score=0.95,
                reasoning="Rule Triggered: High security risk / scam threat detected.",
            )

        # Rule 2: Explicitly Muted Group or Opted-out Business -> Mute
        if reasoning.group_analysis and reasoning.group_analysis.group_muted_by_user:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="mute",
                score=0.90,
                reasoning="Rule Triggered: Group explicitly muted by user.",
            )

        if reasoning.business_analysis and not reasoning.business_analysis.allows_promotions and semantic.promotion_score > 0.4:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="mute",
                score=0.85,
                reasoning="Rule Triggered: Promotional message muted per business opt-out.",
            )

        # Rule 3: High Urgency / Direct User Mention / Payment -> Notify
        if semantic.urgency_score >= 0.65:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="notify",
                score=0.90,
                reasoning="Rule Triggered: High semantic urgency.",
            )

        if reasoning.group_analysis and reasoning.group_analysis.has_user_mention:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="notify",
                score=0.88,
                reasoning="Rule Triggered: Direct user mention in group.",
            )

        if semantic.payment_score >= 0.50:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="notify",
                score=0.85,
                reasoning="Rule Triggered: Financial transaction or payment alert.",
            )

        # Rule 4: DND Window -> Digest unless top priority
        if reasoning.user_profile.in_dnd_window:
            if priority_score >= 0.80:
                return StrategyDecisionResult(
                    strategy_name=self.strategy_name,
                    action="notify",
                    score=0.80,
                    reasoning="Rule Triggered: High priority bypasses DND window.",
                )
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="digest",
                score=0.80,
                reasoning="Rule Triggered: Message arrived during active DND window.",
            )

        # Rule 5: Priority Thresholds
        if priority_score >= 0.60:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="notify",
                score=priority_score,
                reasoning="Rule Triggered: Priority score exceeds notification threshold (>=0.60).",
            )
        elif priority_score >= 0.35:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="digest",
                score=priority_score,
                reasoning="Rule Triggered: Priority score falls in digest range [0.35, 0.60).",
            )

        return StrategyDecisionResult(
            strategy_name=self.strategy_name,
            action="mute",
            score=priority_score,
            reasoning="Rule Triggered: Low priority score (<0.35).",
        )
