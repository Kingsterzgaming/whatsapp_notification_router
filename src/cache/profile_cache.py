"""In-memory thread-safe profile cache for user, group, and business reasoning objects."""

from typing import Dict, Optional, Any
from src.models.personalized_reasoning import (
    UserProfileResult,
    GroupAnalysisResult,
    BusinessAnalysisResult,
)
from src.utils.logger import get_logger

logger = get_logger("ProfileCache")


class ProfileCache:
    """Cache holding pre-computed User Profiles, Group Analyses, and Business Analyses."""

    def __init__(self):
        self._user_profiles: Dict[str, UserProfileResult] = {}
        self._group_analyses: Dict[str, GroupAnalysisResult] = {}
        self._business_analyses: Dict[str, BusinessAnalysisResult] = {}
        self._hits = 0
        self._misses = 0

    def get_user_profile(self, user_id: str) -> Optional[UserProfileResult]:
        """Retrieve cached UserProfileResult by user_id."""
        if user_id in self._user_profiles:
            self._hits += 1
            return self._user_profiles[user_id]
        self._misses += 1
        return None

    def put_user_profile(self, user_id: str, profile: UserProfileResult) -> None:
        """Store UserProfileResult in cache."""
        self._user_profiles[user_id] = profile

    def get_group_analysis(self, group_id: str) -> Optional[GroupAnalysisResult]:
        """Retrieve cached GroupAnalysisResult by group_id."""
        if group_id in self._group_analyses:
            self._hits += 1
            return self._group_analyses[group_id]
        self._misses += 1
        return None

    def put_group_analysis(self, group_id: str, analysis: GroupAnalysisResult) -> None:
        """Store GroupAnalysisResult in cache."""
        self._group_analyses[group_id] = analysis

    def get_business_analysis(self, business_id: str) -> Optional[BusinessAnalysisResult]:
        """Retrieve cached BusinessAnalysisResult by business_id."""
        if business_id in self._business_analyses:
            self._hits += 1
            return self._business_analyses[business_id]
        self._misses += 1
        return None

    def put_business_analysis(self, business_id: str, analysis: BusinessAnalysisResult) -> None:
        """Store BusinessAnalysisResult in cache."""
        self._business_analyses[business_id] = analysis

    def clear(self) -> None:
        """Clear all cached profiles."""
        self._user_profiles.clear()
        self._group_analyses.clear()
        self._business_analyses.clear()
        self._hits = 0
        self._misses = 0

    def stats(self) -> Dict[str, Any]:
        """Return cache health and usage statistics."""
        return {
            "cached_user_profiles": len(self._user_profiles),
            "cached_group_analyses": len(self._group_analyses),
            "cached_business_analyses": len(self._business_analyses),
            "hits": self._hits,
            "misses": self._misses,
        }
