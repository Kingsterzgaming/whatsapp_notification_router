"""Base interface for pluggable personalization reasoning strategies."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any

from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import (
    UserProfileResult,
    GroupAnalysisResult,
    BusinessAnalysisResult,
    EvidenceResult,
)


@dataclass
class StrategyEvaluationResult:
    """Output container for a single strategy's evaluation."""

    strategy_name: str
    importance_score: float
    relevance_score: float
    reasons: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class BasePersonalizationStrategy(ABC):
    """Abstract Base Class for all personalization reasoning strategies."""

    @property
    @abstractmethod
    def strategy_name(self) -> str:
        """Return unique strategy name identifier."""
        pass

    @abstractmethod
    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        user_profile: UserProfileResult,
        group_res: Optional[GroupAnalysisResult] = None,
        biz_res: Optional[BusinessAnalysisResult] = None,
        evidence_res: Optional[EvidenceResult] = None,
    ) -> StrategyEvaluationResult:
        """Evaluate message context and return strategy score and reasons."""
        pass
