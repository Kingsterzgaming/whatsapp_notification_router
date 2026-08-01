"""Voice Analyzer service performing speech-to-text transcription and acoustic/text semantics."""

from pathlib import Path
from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.ai.providers.base_provider import BaseAIProvider
from src.ai.providers.factory import get_ai_provider
from src.models.semantic_result import VoiceAnalysisResult
from src.context.message_context import MessageContext
from src.utils.logger import get_logger

logger = get_logger("VoiceAnalyzer")


class VoiceAnalyzer(BaseService):
    """Service performing speech transcription and intent analysis on voice notes."""

    def __init__(self, ai_provider: Optional[BaseAIProvider] = None):
        self.ai_provider = ai_provider or get_ai_provider()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize service resources."""
        self._is_initialized = True
        logger.info(f"VoiceAnalyzer initialized with provider {self.ai_provider.__class__.__name__}")

    def status(self) -> Dict[str, Any]:
        """Return operational health status."""
        return {
            "service": "VoiceAnalyzer",
            "initialized": self._is_initialized,
            "provider": self.ai_provider.__class__.__name__,
        }

    def analyze_message_voice(
        self, audio_path: Path, message_context: Optional[MessageContext] = None
    ) -> VoiceAnalysisResult:
        """Transcribe speech and analyze voice note content."""
        if not self._is_initialized:
            self.initialize()

        aud_path = Path(audio_path)
        context_dict = message_context.to_dict() if message_context else {}

        if not aud_path.exists():
            logger.warning(f"Voice note file does not exist on disk: {aud_path}")
            return VoiceAnalysisResult(
                speech_status="file_not_found",
                error_message=f"Audio file '{aud_path}' missing from storage.",
                confidence=0.0,
            )

        try:
            logger.debug(f"Executing Voice Note STT and speech analysis for: {aud_path}")
            result = self.ai_provider.analyze_voice(aud_path, context_dict)
            logger.info(f"Voice transcription complete for {aud_path.name}. Speech Status: {result.speech_status}")
            return result
        except Exception as e:
            logger.error(f"Error during voice note analysis for '{aud_path}': {str(e)}")
            return VoiceAnalysisResult(
                speech_status="error",
                error_message=f"Voice note processing error: {str(e)}",
                confidence=0.0,
            )
