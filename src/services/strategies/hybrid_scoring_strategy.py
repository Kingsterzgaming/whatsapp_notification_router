"""Hybrid scoring strategy fusing rule-based, historical pattern, and semantic similarity evaluations."""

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
from src.services.strategies.rule_based_strategy import RuleBasedStrategy
from src.services.strategies.historical_pattern_strategy import HistoricalPatternStrategy
from src.services.strategies.semantic_similarity_strategy import SemanticSimilarityStrategy


class HybridScoringStrategy(BasePersonalizationStrategy):
    """Combines rule-based, historical pattern, and semantic similarity strategies into a unified hybrid score."""

    def __init__(self):
        self.rule_strategy = RuleBasedStrategy()
        self.pattern_strategy = HistoricalPatternStrategy()
        self.semantic_strategy = SemanticSimilarityStrategy()

    @property
    def strategy_name(self) -> str:
        return "hybrid_scoring"

    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        user_profile: UserProfileResult,
        group_res: Optional[GroupAnalysisResult] = None,
        biz_res: Optional[BusinessAnalysisResult] = None,
        evidence_res: Optional[EvidenceResult] = None,
    ) -> StrategyEvaluationResult:
        rule_eval = self.rule_strategy.evaluate(
            context, semantic, user_profile, group_res, biz_res, evidence_res
        )
        pattern_eval = self.pattern_strategy.evaluate(
            context, semantic, user_profile, group_res, biz_res, evidence_res
        )
        semantic_eval = self.semantic_strategy.evaluate(
            context, semantic, user_profile, group_res, biz_res, evidence_res
        )

        # Weighted combination: 40% Rule-Based, 35% Historical Pattern, 25% Semantic Similarity
        hybrid_importance = (
            rule_eval.importance_score * 0.40
            + pattern_eval.importance_score * 0.35
            + semantic_eval.importance_score * 0.25
        )

        hybrid_relevance = (
            rule_eval.relevance_score * 0.40
            + pattern_eval.relevance_score * 0.35
            + semantic_eval.relevance_score * 0.25
        )

        all_reasons = (
            [f"[Rule]: {r}" for r in rule_eval.reasons[:2]]
            + [f"[Pattern]: {r}" for r in pattern_eval.reasons[:2]]
            + [f"[Semantic]: {r}" for r in semantic_eval.reasons[:2]]
        )

        return StrategyEvaluationResult(
            strategy_name=self.strategy_name,
            importance_score=max(0.0, min(1.0, hybrid_importance)),
            relevance_score=max(0.0, min(1.0, hybrid_relevance)),
            reasons=all_reasons,
            metadata={
                "rule_based_score": rule_eval.importance_score,
                "historical_pattern_score": pattern_eval.importance_score,
                "semantic_similarity_score": semantic_eval.importance_score,
            },
        )
