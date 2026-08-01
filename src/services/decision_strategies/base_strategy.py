"""Base interface and output data model for pluggable decision strategies."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any

from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.services.risk_engine import RiskAssessmentResult


@dataclass
class StrategyDecisionResult:
    """Container holding single strategy evaluation output."""

    strategy_name: str
    action: str  # "notify" | "digest" | "mute"
    score: float
    reasoning: str

    def to_dict(self) -> Dict[str, Any]:
        """Serialize StrategyDecisionResult to dictionary."""
        return {
            "strategy_name": self.strategy_name,
            "action": self.action,
            "score": round(self.score, 4),
            "reasoning": self.reasoning,
        }


class BaseDecisionStrategy(ABC):
    """Abstract Base Class for all pluggable notification routing decision strategies."""

    @property
    @abstractmethod
    def strategy_name(self) -> str:
        """Return unique strategy identifier."""
        pass

    @abstractmethod
    def evaluate(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
        priority_score: float,
        risk_result: RiskAssessmentResult,
    ) -> StrategyDecisionResult:
        """Evaluate input objects and determine routing action ('notify', 'digest', 'mute')."""
        pass
