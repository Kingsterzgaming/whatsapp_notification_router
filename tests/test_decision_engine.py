"""Unit tests for Step 4: Decision Engine & Notification Router."""

import unittest
from datetime import datetime

from src.context.message_context import MessageContext
from src.models.records import MessageRecord
from src.models.semantic_result import SemanticUnderstandingResult, TextAnalysisResult
from src.models.personalized_reasoning import (
    PersonalizedReasoningObject,
    UserProfileResult,
    GroupAnalysisResult,
    BusinessAnalysisResult,
    EvidenceResult,
    PersonalizedReasoningScores,
)
from src.services.risk_engine import RiskEngine
from src.services.priority_engine import PriorityEngine
from src.services.message_type_classifier import MessageTypeClassifier
from src.services.reason_generator import ReasonGenerator
from src.services.confidence_engine import ConfidenceEngine
from src.services.decision_strategies import (
    RuleBasedDecisionStrategy,
    HybridDecisionStrategy,
    LLMDecisionStrategy,
    EnsembleDecisionStrategy,
)
from src.services.decision_engine import DecisionEngine


class TestDecisionEngine(unittest.TestCase):
    """Test suite verifying Step 4 Decision Engine and strategy pipeline."""

    def setUp(self):
        """Build test context, semantic results, and reasoning objects."""
        self.message = MessageRecord(
            message_id="msg_test_001",
            user_id="user_me",
            conversation_type="direct",
            sender_user_id="user_123",
            created_at="2026-08-01 10:00:00",
            message_text="Meeting reminder for tomorrow at 10 AM. Please confirm attendance.",
        )
        self.context = MessageContext(
            message=self.message,
            sender=None,
            receiver=None,
            conversation_history=[],
        )

        self.semantic = SemanticUnderstandingResult(
            message_id="msg_test_001",
            text_analysis=TextAnalysisResult(
                raw_text=self.message.message_text,
                urgency_score=0.75,
                event_info=True,
                confidence=0.90,
            ),
            urgency_score=0.75,
            event_score=0.80,
            confidence=0.90,
        )

        self.reasoning = PersonalizedReasoningObject(
            message_id="msg_test_001",
            user_id="user_me",
            user_profile=UserProfileResult(
                user_id="user_me",
                in_dnd_window=False,
            ),
            scores=PersonalizedReasoningScores(
                personal_relevance_score=0.85,
                expected_engagement=0.80,
                overall_personalized_importance=0.82,
                historical_relevance=0.70,
            ),
            evidence=EvidenceResult(
                evidence_message_ids=["msg_past_101", "msg_past_102"],
                evidence_score=0.85,
            ),
        )

    def test_risk_engine_clean_message(self):
        """Verify RiskEngine evaluates clean messages with low risk."""
        engine = RiskEngine()
        engine.initialize()
        risk = engine.evaluate_risk(self.context, self.semantic, self.reasoning)
        self.assertFalse(risk.is_high_risk)
        self.assertLess(risk.risk_score, 0.4)

    def test_risk_engine_scam_detection(self):
        """Verify RiskEngine assigns high risk to scam/phishing indicators."""
        engine = RiskEngine()
        engine.initialize()
        self.semantic.scam_score = 0.85
        self.message.message_text = "URGENT: Verify account and send money immediately to bit.ly/claim"
        risk = engine.evaluate_risk(self.context, self.semantic, self.reasoning)
        self.assertTrue(risk.is_high_risk)
        self.assertGreaterEqual(risk.risk_score, 0.5)

    def test_message_type_classifier(self):
        """Verify MessageTypeClassifier returns correct categorical types."""
        classifier = MessageTypeClassifier()
        classifier.initialize()

        # Test urgent
        self.semantic.urgency_score = 0.85
        msg_type = classifier.classify(self.context, self.semantic, self.reasoning)
        self.assertEqual(msg_type, "urgent")

        # Test payment
        self.semantic.urgency_score = 0.10
        self.semantic.payment_score = 0.90
        msg_type = classifier.classify(self.context, self.semantic, self.reasoning)
        self.assertEqual(msg_type, "payment")

    def test_decision_strategies(self):
        """Verify individual decision strategies produce valid results."""
        priority_engine = PriorityEngine()
        priority_engine.initialize()
        risk_engine = RiskEngine()
        risk_engine.initialize()

        risk = risk_engine.evaluate_risk(self.context, self.semantic, self.reasoning)
        p_score = priority_engine.compute_priority(self.context, self.semantic, self.reasoning, risk)

        rule_strat = RuleBasedDecisionStrategy()
        res_rule = rule_strat.evaluate(self.context, self.semantic, self.reasoning, p_score, risk)
        self.assertIn(res_rule.action, ("notify", "digest", "mute"))

        hybrid_strat = HybridDecisionStrategy()
        res_hybrid = hybrid_strat.evaluate(self.context, self.semantic, self.reasoning, p_score, risk)
        self.assertIn(res_hybrid.action, ("notify", "digest", "mute"))

        ensemble_strat = EnsembleDecisionStrategy()
        res_ens = ensemble_strat.evaluate(self.context, self.semantic, self.reasoning, p_score, risk)
        self.assertIn(res_ens.action, ("notify", "digest", "mute"))

    def test_decision_engine_full_pipeline(self):
        """Verify end-to-end DecisionEngine pipeline execution."""
        engine = DecisionEngine()
        engine.initialize()

        decision = engine.process(self.context, self.semantic, self.reasoning)

        self.assertIsNotNone(decision)
        self.assertEqual(decision.message_id, "msg_test_001")
        self.assertIn(decision.action, ("notify", "digest", "mute"))
        self.assertIn(decision.message_type, MessageTypeClassifier.ALLOWED_TYPES)
        self.assertTrue(len(decision.reason) > 0)
        self.assertGreaterEqual(decision.confidence, 0.0)
        self.assertLessEqual(decision.confidence, 1.0)
        self.assertEqual(decision.evidence_message_ids, "msg_past_101;msg_past_102")
        self.assertIsNotNone(decision.decision_trace)
        self.assertIn("ensemble", decision.decision_trace.strategy_decisions)

    def test_decision_engine_evidence_formatting(self):
        """Verify evidence formatting produces 'none' when no evidence exists."""
        engine = DecisionEngine()
        engine.initialize()

        self.reasoning.evidence.evidence_message_ids = []
        decision = engine.process(self.context, self.semantic, self.reasoning)
        self.assertEqual(decision.evidence_message_ids, "none")


if __name__ == "__main__":
    unittest.main()
