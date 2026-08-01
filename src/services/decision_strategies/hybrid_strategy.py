"""Hybrid Decision Strategy combining multi-factor numerical scoring and dynamic boundary functions."""

from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult
from src.services.decision_strategies.base_strategy import (
    BaseDecisionStrategy,
    StrategyDecisionResult,
)


class HybridDecisionStrategy(BaseDecisionStrategy):
    """Evaluates continuous utility score balancing priority, risk, engagement, and fatigue."""

    @property
    def strategy_name(self) -> str:
        return "hybrid_scoring"

    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
        priority_score: float,
        risk_result: RiskAssessmentResult,
    ) -> StrategyDecisionResult:
        # Calculate utility score
        risk_penalty = risk_result.risk_score * 0.60
        fatigue_penalty = reasoning.user_profile.notification_fatigue_index * 0.20
        dnd_penalty = 0.25 if reasoning.user_profile.in_dnd_window else 0.0

        utility = priority_score - risk_penalty - fatigue_penalty - dnd_penalty

        if risk_result.is_high_risk or utility < 0.15:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="mute",
                score=max(0.0, utility),
                reasoning=f"Hybrid Score: Utility ({utility:.2f}) below mute threshold or high risk.",
            )

        if utility >= 0.45:
            return StrategyDecisionResult(
                strategy_name=self.strategy_name,
                action="notify",
                score=utility,
                reasoning=f"Hybrid Score: High utility ({utility:.2f}) qualifies for immediate notification.",
            )

        return StrategyDecisionResult(
            strategy_name=self.strategy_name,
            action="digest",
            score=utility,
            reasoning=f"Hybrid Score: Moderate utility ({utility:.2f}) routed to daily digest.",
        )
