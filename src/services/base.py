"""Abstract base service interface."""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseService(ABC):
    """Abstract interface for application domain services."""

    @abstractmethod
    def initialize(self) -> None:
        """Initialize service dependencies and resources."""
        pass

    @abstractmethod
    def status(self) -> Dict[str, Any]:
        """Return current service health and operational status."""
        pass
