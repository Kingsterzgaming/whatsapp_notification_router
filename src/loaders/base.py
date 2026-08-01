"""Abstract base class for dataset loaders."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional


class BaseDataLoader(ABC):
    """Abstract interface for dataset loaders."""

    def __init__(self, dataset_dir: Path):
        self.dataset_dir = Path(dataset_dir)

    @abstractmethod
    def validate_exists(self, filename: str) -> bool:
        """Check if target dataset file exists."""
        pass

    @abstractmethod
    def load(self, filename: str, **kwargs: Any) -> Any:
        """Load a dataset file into a DataFrame or list of dicts."""
        pass

    @abstractmethod
    def get_schema_summary(self, filename: str) -> Dict[str, Any]:
        """Extract column types and structural summary of dataset file."""
        pass
