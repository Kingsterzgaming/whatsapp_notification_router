"""Abstract base AI service interface for future AI module extensions.

No AI logic, Gemini API calls, or model interactions are implemented in Step 0.
This module defines abstract contracts for future AI component integration.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BaseAIService(ABC):
    """Abstract contract for future AI and LLM service implementations."""

    @abstractmethod
    def initialize_client(self, api_key: Optional[str] = None) -> None:
        """Initialize connection parameters or SDK clients for AI services."""
        pass

    @abstractmethod
    def process_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process structured request payload through AI components."""
        pass

    @abstractmethod
    def health_check(self) -> bool:
        """Verify availability and connectivity of AI service endpoints."""
        pass
