"""Abstract base class for processing pipelines."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional


class BasePipeline(ABC):
    """Abstract interface for application processing pipelines."""

    @abstractmethod
    def configure(self, config: Dict[str, Any]) -> None:
        """Configure pipeline stages and parameters."""
        pass

    @abstractmethod
    def run(self, input_data: Optional[Any] = None) -> Dict[str, Any]:
        """Execute the pipeline sequence."""
        pass

    @abstractmethod
    def get_status(self) -> Dict[str, Any]:
        """Retrieve execution status and metadata of the pipeline."""
        pass
