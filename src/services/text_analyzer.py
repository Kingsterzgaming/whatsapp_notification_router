"""Text Analyzer service extracting intents, topics, urgency, and entities from message text."""

from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.ai.providers.base_provider import BaseAIProvider
from src.ai.providers.factory import get_ai_provider
from src.models.semantic_result import TextAnalysisResult
from src.context.message_context import MessageContext
from src.utils.logger import get_logger

logger = get_logger("TextAnalyzer")


class TextAnalyzer(BaseService):
    """Service performing NLP understanding and entity extraction on text messages."""

    def __init__(self, ai_provider: Optional[BaseAIProvider] = None):
        self.ai_provider = ai_provider or get_ai_provider()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize service resources and dependencies."""
        self._is_initialized = True
        logger.info(f"TextAnalyzer initialized with provider {self.ai_provider.__class__.__name__}")

    def status(self) -> Dict[str, Any]:
        """Return operational health status."""
        return {
            "service": "TextAnalyzer",
            "initialized": self._is_initialized,
            "provider": self.ai_provider.__class__.__name__,
        }

    def analyze_message_text(
        self, text: str, message_context: Optional[MessageContext] = None
    ) -> TextAnalysisResult:
        """Extract intents, topics, urgency scores, and entities from message text."""
        if not self._is_initialized:
            self.initialize()

        context_dict = message_context.to_dict() if message_context else {}

        try:
            logger.debug(f"Analyzing text content (length: {len(text or '')})")
            result = self.ai_provider.analyze_text(text, context_dict)
            return result
        except Exception as e:
            logger.error(f"Error in TextAnalyzer during message analysis: {str(e)}")
            return TextAnalysisResult(
                raw_text=text or "",
                confidence=0.0,
                spam_indicators=[f"Error during text analysis: {str(e)}"],
            )
