"""Semantic similarity and evidence retrieval strategy evaluating historical topic/entity overlap."""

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


class SemanticSimilarityStrategy(BasePersonalizationStrategy):
    """Evaluates semantic similarity, entity overlap, and evidence match scores."""

    @property
    def strategy_name(self) -> str:
        return "semantic_similarity"

    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        user_profile: UserProfileResult,
        group_res: Optional[GroupAnalysisResult] = None,
        biz_res: Optional[BusinessAnalysisResult] = None,
        evidence_res: Optional[EvidenceResult] = None,
    ) -> StrategyEvaluationResult:
        score = 0.4
        reasons: List[str] = []

        # 1. Semantic Understanding Confidence & Intent
        if semantic.confidence > 0.7:
            score += 0.15
            reasons.append(f"High semantic understanding confidence ({semantic.confidence:.2f}).")

        # 2. Evidence Retrieval Match Score
        if evidence_res and evidence_res.evidence_score > 0.0:
            evidence_boost = evidence_res.evidence_score * 0.4
            score += evidence_boost
            reasons.append(f"Historical evidence similarity score: {evidence_res.evidence_score:.2f}. ({evidence_res.evidence_explanation})")
        else:
            reasons.append("No historical semantic evidence match found.")

        # 3. Extracted Entity Relevance
        ent_dict = semantic.detected_entities.to_dict()
        total_entities = sum(len(v) for v in ent_dict.values())
        if total_entities > 0:
            score += min(0.2, total_entities * 0.05)
            reasons.append(f"Extracted {total_entities} named entities from message.")

        final_score = max(0.0, min(1.0, score))

        return StrategyEvaluationResult(
            strategy_name=self.strategy_name,
            importance_score=final_score,
            relevance_score=final_score,
            reasons=reasons,
        )
