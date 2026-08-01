"""Historical pattern matching strategy evaluating user reaction history, open rates, and engagement trends."""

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


class HistoricalPatternStrategy(BasePersonalizationStrategy):
    """Evaluates statistical behavioral patterns and historical user engagement rates."""

    @property
    def strategy_name(self) -> str:
        return "historical_pattern"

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
        reasons: List[str] = []

        # 1. Overall User Engagement Base
        open_rate = user_profile.open_rate
        reply_rate = user_profile.reply_rate
        dismiss_rate = user_profile.dismissal_rate

        score += (open_rate * 0.2) + (reply_rate * 0.3) - (dismiss_rate * 0.25)
        reasons.append(f"Historical 30d open rate: {open_rate:.2%}, reply rate: {reply_rate:.2%}.")

        # 2. Notification Fatigue Adjustment
        fatigue = user_profile.notification_fatigue_index
        if fatigue > 0.6:
            score -= (fatigue * 0.2)
            reasons.append(f"High notification fatigue index ({fatigue:.2f}).")

        # 3. Group Behavioral Patterns
        if group_res:
            score += (group_res.read_frequency * 0.25) + (group_res.reply_frequency * 0.25) - (group_res.dismiss_frequency * 0.2)
            reasons.append(f"Group read frequency: {group_res.read_frequency:.2f}, reply frequency: {group_res.reply_frequency:.2f}.")

        # 4. Business Interaction History
        if biz_res:
            score += (biz_res.relationship_strength * 0.3) + (biz_res.interaction_probability * 0.3)
            reasons.append(f"Business relationship strength: {biz_res.relationship_strength:.2f}, interaction probability: {biz_res.interaction_probability:.2f}.")

        final_score = max(0.0, min(1.0, score))

        return StrategyEvaluationResult(
            strategy_name=self.strategy_name,
            importance_score=final_score,
            relevance_score=final_score,
            reasons=reasons,
        )
