"""Abstract base validator interface."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List


class BaseValidator(ABC):
    """Abstract interface for dataset and data structure validators."""

    @abstractmethod
    def validate(self) -> Dict[str, Any]:
        """Execute validation suite and return structured validation status report."""
        pass

    @abstractmethod
    def check_schema(self, data: Any, expected_columns: List[str]) -> bool:
        """Verify data payload complies with expected schema attributes."""
        pass
