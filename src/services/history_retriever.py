"""History Retriever searching historical messages across sender, group, business, topic, and entity axes."""

from typing import Dict, Any, List, Optional, Set

from src.services.base import BaseService
from src.models.records import MessageHistoryRecord
from src.models.semantic_result import SemanticUnderstandingResult
from src.context.message_context import MessageContext
from src.cache.history_cache import HistoryCache
from src.utils.logger import get_logger

logger = get_logger("HistoryRetriever")


class HistoryRetriever(BaseService):
    """Retriever finding candidate historical messages matching an incoming message's context."""

    def __init__(self, history_cache: Optional[HistoryCache] = None):
        self.history_cache = history_cache or HistoryCache()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize retriever resources."""
        self._is_initialized = True
        logger.info("HistoryRetriever initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational health status."""
        return {
            "service": "HistoryRetriever",
            "initialized": self._is_initialized,
            "cache_stats": self.history_cache.stats(),
        }

    def retrieve_candidates(
        self,
        context: MessageContext,
        semantic: Optional[SemanticUnderstandingResult] = None,
        max_candidates: int = 20,
    ) -> List[MessageHistoryRecord]:
        """Retrieve candidate historical messages matching sender, business, group, or semantic topic."""
        if not self._is_initialized:
            self.initialize()

        if not context or not context.message:
            return []

        msg = context.message
        user_id = msg.user_id
        cache_key = f"{msg.message_id}:{user_id}:{msg.group_id}:{msg.business_id}"

        cached = self.history_cache.get_retrieved_history(cache_key)
        if cached is not None:
            return cached

        # Search candidates in context's conversation history
        history_pool: List[MessageHistoryRecord] = context.conversation_history or []

        if not history_pool:
            self.history_cache.put_retrieved_history(cache_key, [])
            return []

        # Multi-axis filtering & candidate collection
        matched_candidates: Set[str] = set()
        candidates: List[MessageHistoryRecord] = []

        sender_id = msg.sender_user_id
        biz_id = msg.business_id
        grp_id = msg.group_id

        # Collect keywords and entities if semantic result available
        keywords = self._extract_keywords(msg.message_text)
        entities_list: List[str] = []
        if semantic and semantic.detected_entities:
            ent_dict = semantic.detected_entities.to_dict()
            for vals in ent_dict.values():
                entities_list.extend([str(v).lower() for v in vals])

        for item in history_pool:
            if item.message_id in matched_candidates:
                continue

            # Check axis matches
            is_same_sender = bool(sender_id and item.sender_user_id == sender_id)
            is_same_biz = bool(biz_id and item.business_id == biz_id)
            is_same_grp = bool(grp_id and item.group_id == grp_id)
            is_same_conv_type = bool(msg.conversation_type and item.conversation_type == msg.conversation_type)

            # Check text similarity / keyword match
            item_text = (item.message_text or "").lower()
            has_kw_match = any(kw in item_text for kw in keywords) if keywords else False
            has_entity_match = any(ent in item_text for ent in entities_list) if entities_list else False

            if is_same_sender or is_same_biz or is_same_grp or (is_same_conv_type and (has_kw_match or has_entity_match)):
                matched_candidates.add(item.message_id)
                candidates.append(item)

            if len(candidates) >= max_candidates:
                break

        # Fallback: if no specific axis matched, return recent pool items
        if not candidates and history_pool:
            candidates = history_pool[:max_candidates]

        self.history_cache.put_retrieved_history(cache_key, candidates)
        return candidates

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract significant keywords from text for matching."""
        if not text:
            return []
        stopwords = {"the", "a", "an", "is", "are", "to", "for", "in", "on", "and", "or", "of", "with", "this", "that", "your", "my", "hi", "hello"}
        words = [w.strip().lower() for w in text.split() if len(w.strip()) > 2]
        return [w for w in words if w not in stopwords][:10]
