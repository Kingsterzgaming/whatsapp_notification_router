"""Evidence Selector ranking retrieved historical messages and selecting top supporting evidence."""

from typing import Dict, Any, List, Optional, Tuple

from src.services.base import BaseService
from src.models.records import MessageHistoryRecord
from src.models.semantic_result import SemanticUnderstandingResult
from src.models.personalized_reasoning import EvidenceResult
from src.context.message_context import MessageContext
from src.cache.history_cache import HistoryCache
from src.utils.logger import get_logger

logger = get_logger("EvidenceSelector")


class EvidenceSelector(BaseService):
    """Engine scoring and selecting top supporting historical evidence messages."""

    def __init__(self, history_cache: Optional[HistoryCache] = None):
        self.history_cache = history_cache or HistoryCache()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize evidence selector resources."""
        self._is_initialized = True
        logger.info("EvidenceSelector initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational status."""
        return {
            "service": "EvidenceSelector",
            "initialized": self._is_initialized,
            "cache_stats": self.history_cache.stats(),
        }

    def select_evidence(
        self,
        context: MessageContext,
        semantic: SemanticUnderstandingResult,
        candidate_history: List[MessageHistoryRecord],
        top_k: int = 3,
    ) -> EvidenceResult:
        """Rank candidates and select top supporting evidence message records."""
        if not self._is_initialized:
            self.initialize()

        msg_id = context.message.message_id
        cached = self.history_cache.get_evidence(msg_id)
        if cached:
            return cached

        if not candidate_history:
            res = EvidenceResult(
                evidence_message_ids=["none"],
                evidence_score=0.0,
                evidence_explanation="No matching historical messages found in conversation history.",
                supporting_messages=[],
            )
            self.history_cache.put_evidence(msg_id, res)
            return res

        scored_candidates: List[Tuple[float, MessageHistoryRecord, str]] = []

        target_text = (context.message.message_text or "").lower()
        target_sender = context.message.sender_user_id
        target_biz = context.message.business_id
        target_grp = context.message.group_id
        target_intent = semantic.detected_intent

        for cand in candidate_history:
            score = 0.0
            reasons = []

            # 1. Exact Entity / Context Match
            if target_biz and cand.business_id == target_biz:
                score += 0.40
                reasons.append(f"Same business ('{target_biz}')")
            if target_sender and cand.sender_user_id == target_sender:
                score += 0.35
                reasons.append(f"Same sender ('{target_sender}')")
            if target_grp and cand.group_id == target_grp:
                score += 0.30
                reasons.append(f"Same group ('{target_grp}')")

            # 2. Text / Jaccard Keyword Overlap
            cand_text = (cand.message_text or "").lower()
            overlap_score = self._compute_text_overlap(target_text, cand_text)
            if overlap_score > 0.1:
                score += (overlap_score * 0.35)
                reasons.append(f"Text similarity score ({overlap_score:.2f})")

            # 3. Media Type Match
            if context.message.media_type and cand.media_type == context.message.media_type:
                score += 0.10
                reasons.append(f"Same media type ('{cand.media_type}')")

            explanation = "; ".join(reasons) if reasons else "General conversational context match."
            scored_candidates.append((score, cand, explanation))

        # Sort by score descending
        scored_candidates.sort(key=lambda x: x[0], reverse=True)

        top_candidates = scored_candidates[:top_k]

        # Filter out very low quality matches (< 0.15) unless top candidate
        valid_evidence = [item for item in top_candidates if item[0] >= 0.15]

        if not valid_evidence:
            res = EvidenceResult(
                evidence_message_ids=["none"],
                evidence_score=0.0,
                evidence_explanation="Historical candidates found, but none exceeded similarity threshold.",
                supporting_messages=[],
            )
            self.history_cache.put_evidence(msg_id, res)
            return res

        evidence_ids = [item[1].message_id for item in valid_evidence]
        top_score = valid_evidence[0][0]
        combined_explanation = f"Matched {len(valid_evidence)} historical messages. Primary reason: {valid_evidence[0][2]}"

        supporting_info = [
            {
                "message_id": item[1].message_id,
                "score": round(item[0], 4),
                "created_at": item[1].created_at,
                "message_text": item[1].message_text[:100],
                "match_reason": item[2],
            }
            for item in valid_evidence
        ]

        result = EvidenceResult(
            evidence_message_ids=evidence_ids,
            evidence_score=min(1.0, top_score),
            evidence_explanation=combined_explanation,
            supporting_messages=supporting_info,
        )

        self.history_cache.put_evidence(msg_id, result)
        return result

    def _compute_text_overlap(self, text1: str, text2: str) -> float:
        """Compute Jaccard similarity between two text strings."""
        if not text1 or not text2:
            return 0.0

        set1 = set(text1.split())
        set2 = set(text2.split())

        intersection = set1.intersection(set2)
        union = set1.union(set2)

        if not union:
            return 0.0

        return len(intersection) / len(union)
