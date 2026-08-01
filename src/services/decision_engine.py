"""Main Decision Engine orchestrating risk assessment, priority calculation, strategy ensemble, confidence estimation, reason generation, and decision trace compilation."""

import time
from typing import Dict, Any, List, Optional

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import PersonalizedReasoningObject
from src.models.decision import DecisionTrace, DecisionObject
from src.services.risk_engine import RiskEngine
from src.services.priority_engine import PriorityEngine
from src.services.message_type_classifier import MessageTypeClassifier
from src.services.reason_generator import ReasonGenerator
from src.services.confidence_engine import ConfidenceEngine
from src.services.decision_strategies import (
    BaseDecisionStrategy,
    RuleBasedDecisionStrategy,
    HybridDecisionStrategy,
    LLMDecisionStrategy,
    EnsembleDecisionStrategy,
)
from src.utils.logger import get_logger

logger = get_logger("DecisionEngine")


class DecisionEngine(BaseService):
    """Engine deciding message routing actions ('notify', 'digest', 'mute') using pluggable decision strategies."""

    def __init__(
        self,
        strategies: Optional[List[BaseDecisionStrategy]] = None,
        master_strategy: Optional[BaseDecisionStrategy] = None,
    ):
        self.risk_engine = RiskEngine()
        self.priority_engine = PriorityEngine()
        self.type_classifier = MessageTypeClassifier()
        self.reason_generator = ReasonGenerator()
        self.confidence_engine = ConfidenceEngine()

        # Pluggable decision strategy list
        self.strategies: List[BaseDecisionStrategy] = strategies or [
            RuleBasedDecisionStrategy(),
            HybridDecisionStrategy(),
            LLMDecisionStrategy(),
        ]

        # Ensemble or master decision strategy
        self.master_strategy = master_strategy or EnsembleDecisionStrategy(
            sub_strategies=self.strategies
        )

        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize all sub-engines."""
        self.risk_engine.initialize()
        self.priority_engine.initialize()
        self.type_classifier.initialize()
        self.reason_generator.initialize()
        self.confidence_engine.initialize()
        self._is_initialized = True
        logger.info("DecisionEngine initialized with pluggable strategy architecture.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "DecisionEngine",
            "initialized": self._is_initialized,
            "registered_strategies": [s.strategy_name for s in self.strategies],
            "master_strategy": self.master_strategy.strategy_name,
        }

    def process(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        reasoning: PersonalizedReasoningObject,
    ) -> DecisionObject:
        """Process incoming objects and output a comprehensive DecisionObject."""
        start_time = time.time()
        warnings: List[str] = []
        errors: List[str] = []

        if not self._is_initialized:
            self.initialize()

        if not context or not context.message:
            raise ValueError("MessageContext and MessageRecord must not be None")

        msg = context.message
        msg_id = msg.message_id

        # 1. Evaluate Security & Safety Risk
        risk_res = self.risk_engine.evaluate_risk(context, semantic, reasoning)

        # 2. Compute Priority Score
        priority_score = self.priority_engine.compute_priority(context, semantic, reasoning, risk_res)

        # 3. Classify Message Type
        msg_type = self.type_classifier.classify(context, semantic, reasoning, risk_res)

        # 4. Evaluate Pluggable Decision Strategies
        strategy_decisions: Dict[str, str] = {}
        strategy_scores: Dict[str, float] = {}
        strategy_reasonings: List[str] = []

        for strat in self.strategies:
            try:
                eval_res = strat.evaluate(context, semantic, reasoning, priority_score, risk_res)
                strategy_decisions[strat.strategy_name] = eval_res.action
                strategy_scores[strat.strategy_name] = eval_res.score
                strategy_reasonings.append(f"[{strat.strategy_name}]: {eval_res.reasoning}")
            except Exception as e:
                logger.error(f"Strategy '{strat.strategy_name}' evaluation error for msg '{msg_id}': {str(e)}")
                warnings.append(f"Strategy '{strat.strategy_name}' error: {str(e)}")

        # 5. Execute Master / Ensemble Strategy to generate Final Action
        final_action = "digest"
        try:
            ensemble_res = self.master_strategy.evaluate(context, semantic, reasoning, priority_score, risk_res)
            final_action = ensemble_res.action
            strategy_decisions[self.master_strategy.strategy_name] = ensemble_res.action
            strategy_scores[self.master_strategy.strategy_name] = ensemble_res.score
            strategy_reasonings.append(f"[ensemble]: {ensemble_res.reasoning}")
        except Exception as e:
            logger.error(f"Master strategy error for msg '{msg_id}': {str(e)}")
            errors.append(f"Master strategy failure: {str(e)}")
            # Fallback based on priority and risk
            final_action = "mute" if risk_res.is_high_risk else ("notify" if priority_score >= 0.6 else "digest")

        # 6. Generate Human-Readable Reason
        reason_str = self.reason_generator.generate_reason(
            action=final_action,
            message_type=msg_type,
            context=context,
            semantic=semantic,
            reasoning=reasoning,
            risk=risk_res,
        )

        # 7. Compute Decision Confidence
        confidence_val = self.confidence_engine.compute_confidence(
            strategy_decisions=strategy_decisions,
            final_action=final_action,
            semantic=semantic,
            reasoning=reasoning,
            risk=risk_res,
        )

        # 8. Format Evidence IDs (semicolon-separated string or "none")
        evidence_str = "none"
        if reasoning and reasoning.evidence and reasoning.evidence.evidence_message_ids:
            ids = [i for i in reasoning.evidence.evidence_message_ids if i and i.lower() != "none"]
            if ids:
                evidence_str = ";".join(ids)

        # 9. Build Internal Explainable DecisionTrace
        trace = DecisionTrace(
            semantic_urgency=semantic.urgency_score,
            personal_importance=reasoning.scores.personal_relevance_score,
            group_importance=reasoning.scores.group_importance_score,
            business_trust=reasoning.business_analysis.trust_score if reasoning.business_analysis else 0.5,
            spam_risk=risk_res.spam_score,
            scam_risk=risk_res.scam_score,
            overall_risk=risk_res.risk_score,
            notification_fatigue=reasoning.scores.notification_fatigue,
            in_dnd_window=reasoning.user_profile.in_dnd_window,
            evidence_score=reasoning.evidence.evidence_score,
            strategy_decisions=strategy_decisions,
            strategy_scores=strategy_scores,
            reasoning_steps=strategy_reasonings,
        )

        elapsed_ms = (time.time() - start_time) * 1000.0

        # Log detailed execution parameters
        logger.info(
            f"Decision Complete | MsgID: {msg_id} | Action: {final_action.upper()} | "
            f"Type: {msg_type} | Priority: {priority_score:.4f} | Risk: {risk_res.risk_score:.4f} | "
            f"Confidence: {confidence_val:.4f} | Evidence: {evidence_str} | Time: {elapsed_ms:.2f}ms"
        )

        return DecisionObject(
            message_id=msg_id,
            action=final_action,
            message_type=msg_type,
            reason=reason_str,
            confidence=confidence_val,
            evidence_message_ids=evidence_str,
            priority_score=priority_score,
            risk_score=risk_res.risk_score,
            importance_score=reasoning.scores.overall_personalized_importance,
            decision_trace=trace,
            execution_time_ms=elapsed_ms,
            warnings=warnings,
            errors=errors,
        )
