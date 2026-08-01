"""Ensemble Decision Strategy consolidating predictions from multiple sub-strategies via weighted consensus voting."""

from typing import List, Optional, Dict

from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult
from src.services.decision_strategies.base_strategy import (
    BaseDecisionStrategy,
    StrategyDecisionResult,
)
from src.services.decision_strategies.rule_based_strategy import RuleBasedDecisionStrategy
from src.services.decision_strategies.hybrid_strategy import HybridDecisionStrategy
from src.services.decision_strategies.llm_decision_strategy import LLMDecisionStrategy


class EnsembleDecisionStrategy(BaseDecisionStrategy):
    """Ensemble strategy aggregating rule-based, hybrid, and LLM strategies via weighted majority voting."""

    def __init__(
        self,
        sub_strategies: Optional[List[BaseDecisionStrategy]] = None,
        weights: Optional[Dict[str, float]] = None,
    ):
        self.sub_strategies: List[BaseDecisionStrategy] = sub_strategies or [
            RuleBasedDecisionStrategy(),
            HybridDecisionStrategy(),
            LLMDecisionStrategy(),
        ]
        self.weights: Dict[str, float] = weights or {
            "rule_based": 0.40,
            "hybrid_scoring": 0.35,
            "llm_assisted": 0.25,
        }

    @property
    def strategy_name(self) -> str:
        return "ensemble"

    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
        priority_score: float,
        risk_result: RiskAssessmentResult,
    ) -> StrategyDecisionResult:
        votes: Dict[str, float] = {"notify": 0.0, "digest": 0.0, "mute": 0.0}
        sub_results: List[StrategyDecisionResult] = []

        for strat in self.sub_strategies:
            res = strat.evaluate(context, semantic, reasoning, priority_score, risk_result)
            sub_results.append(res)
            weight = self.weights.get(strat.strategy_name, 0.33)
            votes[res.action] += (weight * res.score)

        # High security risk hard check override across ensemble
        if risk_result.is_high_risk:
            winning_action = "mute"
            confidence_score = 0.95
            reasoning_summary = "Ensemble Override: Security risk threshold exceeded."
        else:
            winning_action = max(votes, key=votes.get)
            confidence_score = votes[winning_action] / sum(self.weights.values())
            sub_summary = "; ".join([f"{r.strategy_name}->{r.action}" for r in sub_results])
            reasoning_summary = f"Ensemble Consensus ({winning_action.upper()}): {sub_summary}"

        return StrategyDecisionResult(
            strategy_name=self.strategy_name,
            action=winning_action,
            score=max(0.0, min(1.0, confidence_score)),
            reasoning=reasoning_summary,
        )
