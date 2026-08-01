"""In-memory cache for historical message retrieval and evidence selection outputs."""

from typing import Dict, List, Optional, Any
from src.models.personalized_reasoning import EvidenceResult
from src.utils.logger import get_logger

logger = get_logger("HistoryCache")


class HistoryCache:
    """Cache storing evidence results and historical retrieval matches per message_id."""

    def __init__(self):
        self._evidence_cache: Dict[str, EvidenceResult] = {}
        self._retrieval_cache: Dict[str, List[Any]] = {}
        self._hits = 0
        self._misses = 0

    def get_evidence(self, message_id: str) -> Optional[EvidenceResult]:
        """Retrieve cached EvidenceResult by message_id."""
        if message_id in self._evidence_cache:
            self._hits += 1
            return self._evidence_cache[message_id]
        self._misses += 1
        return None

    def put_evidence(self, message_id: str, evidence: EvidenceResult) -> None:
        """Store EvidenceResult in cache."""
        self._evidence_cache[message_id] = evidence

    def get_retrieved_history(self, cache_key: str) -> Optional[List[Any]]:
        """Retrieve cached historical message list by query/context key."""
        if cache_key in self._retrieval_cache:
            self._hits += 1
            return self._retrieval_cache[cache_key]
        self._misses += 1
        return None

    def put_retrieved_history(self, cache_key: str, records: List[Any]) -> None:
        """Store retrieved history in cache."""
        self._retrieval_cache[cache_key] = records

    def clear(self) -> None:
        """Clear all history caches."""
        self._evidence_cache.clear()
        self._retrieval_cache.clear()
        self._hits = 0
        self._misses = 0

    def stats(self) -> Dict[str, Any]:
        """Return cache usage statistics."""
        return {
            "cached_evidence": len(self._evidence_cache),
            "cached_retrievals": len(self._retrieval_cache),
            "hits": self._hits,
            "misses": self._misses,
        }
