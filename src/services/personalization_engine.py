"""Personalization Engine orchestrating user profiling, group/business reasoning, history retrieval, evidence selection, and multi-strategy fusion."""

import time
from typing import Dict, Any, List, Optional

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import (
    UserProfileResult,
    GroupAnalysisResult,
    BusinessAnalysisResult,
    EvidenceResult,
    PersonalizedReasoningScores,
    PersonalizedReasoningObject,
)
from src.services.user_profile_engine import UserProfileEngine
from src.services.group_reasoner import GroupReasoner
from src.services.business_reasoner import BusinessReasoner
from src.services.history_retriever import HistoryRetriever
from src.services.evidence_selector import EvidenceSelector
from src.services.strategies import (
    BasePersonalizationStrategy,
    RuleBasedStrategy,
    HistoricalPatternStrategy,
    SemanticSimilarityStrategy,
    HybridScoringStrategy,
)
from src.cache.profile_cache import ProfileCache
from src.cache.history_cache import HistoryCache
from src.utils.logger import get_logger

logger = get_logger("PersonalizationEngine")


class PersonalizationEngine(BaseService):
    """Engine orchestrating Step 3 User Personalization & Historical Reasoning."""

    def __init__(
        self,
        profile_cache: Optional[ProfileCache] = None,
        history_cache: Optional[HistoryCache] = None,
        strategies: Optional[List[BasePersonalizationStrategy]] = None,
    ):
        self.profile_cache = profile_cache or ProfileCache()
        self.history_cache = history_cache or HistoryCache()

        self.user_profile_engine = UserProfileEngine(profile_cache=self.profile_cache)
        self.group_reasoner = GroupReasoner(profile_cache=self.profile_cache)
        self.business_reasoner = BusinessReasoner(profile_cache=self.profile_cache)
        self.history_retriever = HistoryRetriever(history_cache=self.history_cache)
        self.evidence_selector = EvidenceSelector(history_cache=self.history_cache)

        # Register default pluggable strategies if none supplied
        self.strategies: List[BasePersonalizationStrategy] = strategies or [
            RuleBasedStrategy(),
            HistoricalPatternStrategy(),
            SemanticSimilarityStrategy(),
            HybridScoringStrategy(),
        ]

        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize all underlying engines and components."""
        self.user_profile_engine.initialize()
        self.group_reasoner.initialize()
        self.business_reasoner.initialize()
        self.history_retriever.initialize()
        self.evidence_selector.initialize()
        self._is_initialized = True
        logger.info(f"PersonalizationEngine initialized with {len(self.strategies)} strategies.")

    def status(self) -> Dict[str, Any]:
        """Return engine health and sub-component status."""
        return {
            "service": "PersonalizationEngine",
            "initialized": self._is_initialized,
            "strategies_registered": [s.strategy_name for s in self.strategies],
            "profile_cache": self.profile_cache.stats(),
            "history_cache": self.history_cache.stats(),
        }

    def process(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
    ) -> PersonalizedReasoningObject:
        """Produce a complete PersonalizedReasoningObject for an incoming message context and semantic result."""
        start_time = time.time()
        warnings: List[str] = []
        errors: List[str] = []

        if not context or not context.message:
            raise ValueError("MessageContext and MessageRecord must not be None")

        msg = context.message
        user_id = msg.user_id

        # Task 1: User Profile Engine
        user_profile: UserProfileResult
        try:
            user_profile = self.user_profile_engine.get_profile(user_id=user_id, context=context)
        except Exception as e:
            logger.error(f"Error in UserProfileEngine for user {user_id}: {str(e)}")
            errors.append(f"UserProfileEngine error: {str(e)}")
            user_profile = UserProfileResult(user_id=user_id)

        # Task 2: Group Importance Engine
        group_res: Optional[GroupAnalysisResult] = None
        if msg.conversation_type == "group" or msg.group_id:
            try:
                group_res = self.group_reasoner.analyze_group(context)
            except Exception as e:
                logger.error(f"Error in GroupReasoner for group {msg.group_id}: {str(e)}")
                warnings.append(f"GroupReasoner warning: {str(e)}")

        # Task 3: Business Trust Engine
        biz_res: Optional[BusinessAnalysisResult] = None
        if msg.conversation_type == "business" or msg.business_id:
            try:
                biz_res = self.business_reasoner.analyze_business(context)
            except Exception as e:
                logger.error(f"Error in BusinessReasoner for business {msg.business_id}: {str(e)}")
                warnings.append(f"BusinessReasoner warning: {str(e)}")

        # Task 4: Message History Retrieval
        candidate_history = []
        retrieval_start = time.time()
        try:
            candidate_history = self.history_retriever.retrieve_candidates(context=context, semantic=semantic)
        except Exception as e:
            logger.error(f"Error in HistoryRetriever for msg {msg.message_id}: {str(e)}")
            warnings.append(f"HistoryRetriever warning: {str(e)}")
        retrieval_time_ms = (time.time() - retrieval_start) * 1000.0

        # Task 5: Evidence Selection
        evidence_res: EvidenceResult
        try:
            evidence_res = self.evidence_selector.select_evidence(
                context=context, semantic=semantic, candidate_history=candidate_history
            )
        except Exception as e:
            logger.error(f"Error in EvidenceSelector for msg {msg.message_id}: {str(e)}")
            warnings.append(f"EvidenceSelector warning: {str(e)}")
            evidence_res = EvidenceResult(
                evidence_message_ids=["none"],
                evidence_explanation=f"Evidence selection error: {str(e)}"
            )

        # Task 6: Multi-Strategy Evaluation & Feature Fusion
        strategy_scores: Dict[str, float] = {}
        all_explanations: List[str] = []

        hybrid_eval = None
        for strat in self.strategies:
            try:
                eval_res = strat.evaluate(
                    context=context,
                    semantic=semantic,
                    user_profile=user_profile,
                    group_res=group_res,
                    biz_res=biz_res,
                    evidence_res=evidence_res,
                )
                strategy_scores[strat.strategy_name] = eval_res.importance_score
                all_explanations.extend([f"[{strat.strategy_name}]: {r}" for r in eval_res.reasons])

                if strat.strategy_name == "hybrid_scoring":
                    hybrid_eval = eval_res
            except Exception as e:
                logger.error(f"Strategy '{strat.strategy_name}' evaluation error: {str(e)}")
                warnings.append(f"Strategy '{strat.strategy_name}' error: {str(e)}")

        # Synthesize multi-dimensional scores
        user_imp = user_profile.engagement_score
        grp_imp = group_res.group_importance_score if group_res else 0.0
        biz_imp = biz_res.business_importance_score if biz_res else 0.0
        urgency_adj = semantic.urgency_score
        hist_rel = evidence_res.evidence_score
        fatigue = user_profile.notification_fatigue_index
        repetition = min(1.0, msg.forwarded_count * 0.2) + (0.3 if semantic.promotion_score > 0.5 else 0.0)

        personal_rel = hybrid_eval.relevance_score if hybrid_eval else (user_imp * 0.5 + grp_imp * 0.3 + biz_imp * 0.2)
        expected_eng = max(0.0, min(1.0, (user_profile.open_rate * 0.4 + user_profile.reply_rate * 0.6) - fatigue * 0.3))

        overall_importance = hybrid_eval.importance_score if hybrid_eval else (
            (personal_rel * 0.35)
            + (urgency_adj * 0.25)
            + (hist_rel * 0.20)
            + (grp_imp * 0.10)
            + (biz_imp * 0.10)
            - (fatigue * 0.15)
        )
        overall_importance = max(0.0, min(1.0, overall_importance))

        scores = PersonalizedReasoningScores(
            user_importance_score=user_imp,
            business_importance_score=biz_imp,
            group_importance_score=grp_imp,
            personal_relevance_score=personal_rel,
            urgency_adjustment=urgency_adj,
            historical_relevance=hist_rel,
            notification_fatigue=fatigue,
            repetition_score=repetition,
            expected_engagement=expected_eng,
            overall_personalized_importance=overall_importance,
        )

        elapsed_ms = (time.time() - start_time) * 1000.0

        # Task 9: Detailed Logging as required
        p_stats = self.profile_cache.stats()
        logger.info(
            f"Message [{msg.message_id}] User [{user_id}] | "
            f"RetrievalTime: {retrieval_time_ms:.2f}ms | TotalTime: {elapsed_ms:.2f}ms | "
            f"EvidenceIDs: {evidence_res.evidence_message_ids} | "
            f"OverallImportance: {overall_importance:.4f} | "
            f"CacheHits: {p_stats.get('hits', 0)} | Warnings: {len(warnings)} | Errors: {len(errors)}"
        )

        return PersonalizedReasoningObject(
            message_id=msg.message_id,
            user_id=user_id,
            user_profile=user_profile,
            group_analysis=group_res,
            business_analysis=biz_res,
            evidence=evidence_res,
            scores=scores,
            strategy_scores=strategy_scores,
            reasoning_explanations=all_explanations,
            execution_time_ms=elapsed_ms,
            warnings=warnings,
            errors=errors,
        )
