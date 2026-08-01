"""Unit tests for Step 3 User Personalization & Historical Reasoning Engine."""

import unittest
from pathlib import Path

from src.config.settings import get_settings
from src.cache.dataset_cache import DatasetCache
from src.context.context_builder import ContextBuilder
from src.pipelines.multimodal_pipeline import MultimodalUnderstandingPipeline
from src.models.personalized_reasoning import (
    UserProfileResult,
    GroupAnalysisResult,
    BusinessAnalysisResult,
    EvidenceResult,
    PersonalizedReasoningObject,
)
from src.cache.profile_cache import ProfileCache
from src.cache.history_cache import HistoryCache
from src.services.user_profile_engine import UserProfileEngine
from src.services.group_reasoner import GroupReasoner
from src.services.business_reasoner import BusinessReasoner
from src.services.history_retriever import HistoryRetriever
from src.services.evidence_selector import EvidenceSelector
from src.services.strategies import (
    RuleBasedStrategy,
    HistoricalPatternStrategy,
    SemanticSimilarityStrategy,
    HybridScoringStrategy,
)
from src.services.personalization_engine import PersonalizationEngine


class TestPersonalizationEngineComponents(unittest.TestCase):
    """Test individual component engines and caching layers."""

    @classmethod
    def setUpClass(cls):
        cls.settings = get_settings()
        cls.dataset_cache = DatasetCache(cls.settings.dataset_dir)
        cls.dataset_cache.load_all()
        cls.builder = ContextBuilder(cls.dataset_cache)
        cls.contexts = cls.builder.build_all_contexts()
        cls.multimodal_pipeline = MultimodalUnderstandingPipeline()

    def setUp(self):
        self.profile_cache = ProfileCache()
        self.history_cache = HistoryCache()
        self.user_profile_engine = UserProfileEngine(profile_cache=self.profile_cache)
        self.group_reasoner = GroupReasoner(profile_cache=self.profile_cache)
        self.business_reasoner = BusinessReasoner(profile_cache=self.profile_cache)
        self.history_retriever = HistoryRetriever(history_cache=self.history_cache)
        self.evidence_selector = EvidenceSelector(history_cache=self.history_cache)

        self.user_profile_engine.initialize()
        self.group_reasoner.initialize()
        self.business_reasoner.initialize()
        self.history_retriever.initialize()
        self.evidence_selector.initialize()

    def test_user_profile_engine(self):
        ctx = self.contexts[0]
        user_id = ctx.message.user_id
        profile = self.user_profile_engine.get_profile(user_id, context=ctx)

        self.assertIsInstance(profile, UserProfileResult)
        self.assertEqual(profile.user_id, user_id)
        self.assertGreaterEqual(profile.open_rate, 0.0)
        self.assertLessEqual(profile.open_rate, 1.0)
        self.assertIsInstance(profile.active_hours, list)
        self.assertIsInstance(profile.quiet_hours, list)

    def test_group_reasoner(self):
        grp_ctx = next((c for c in self.contexts if c.message.conversation_type == "group"), None)
        if grp_ctx:
            res = self.group_reasoner.analyze_group(grp_ctx)
            self.assertIsInstance(res, GroupAnalysisResult)
            self.assertEqual(res.group_id, grp_ctx.group.group_id)
            self.assertGreaterEqual(res.group_importance_score, 0.0)
            self.assertLessEqual(res.group_importance_score, 1.0)

    def test_business_reasoner(self):
        biz_ctx = next((c for c in self.contexts if c.message.conversation_type == "business"), None)
        if biz_ctx:
            res = self.business_reasoner.analyze_business(biz_ctx)
            self.assertIsInstance(res, BusinessAnalysisResult)
            self.assertEqual(res.business_id, biz_ctx.business.business_id)
            self.assertGreaterEqual(res.trust_score, 0.0)
            self.assertLessEqual(res.trust_score, 1.0)
            self.assertGreaterEqual(res.relationship_strength, 0.0)

    def test_history_retriever_and_evidence_selector(self):
        ctx = self.contexts[0]
        semantic_res = self.multimodal_pipeline.process_context(ctx)

        candidates = self.history_retriever.retrieve_candidates(ctx, semantic_res)
        self.assertIsInstance(candidates, list)

        evidence_res = self.evidence_selector.select_evidence(ctx, semantic_res, candidates)
        self.assertIsInstance(evidence_res, EvidenceResult)
        self.assertIsInstance(evidence_res.evidence_message_ids, list)
        self.assertGreaterEqual(evidence_res.evidence_score, 0.0)

    def test_pluggable_strategies_and_fusion(self):
        ctx = self.contexts[0]
        semantic_res = self.multimodal_pipeline.process_context(ctx)

        engine = PersonalizationEngine()
        engine.initialize()

        res = engine.process(ctx, semantic_res)

        self.assertIsInstance(res, PersonalizedReasoningObject)
        self.assertEqual(res.message_id, ctx.message.message_id)
        self.assertIn("rule_based", res.strategy_scores)
        self.assertIn("historical_pattern", res.strategy_scores)
        self.assertIn("semantic_similarity", res.strategy_scores)
        self.assertIn("hybrid_scoring", res.strategy_scores)

        # Confirm dictionary output structure
        d = res.to_dict()
        self.assertIn("strategy_scores", d)
        self.assertIn("scores", d)
        self.assertIn("user_profile", d)
        self.assertIn("evidence", d)


if __name__ == "__main__":
    unittest.main()
