"""Abstract base provider interface for AI / LLM multimodal understanding engines."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, Any, Optional

from src.models.semantic_result import TextAnalysisResult, ImageAnalysisResult, VoiceAnalysisResult


class BaseAIProvider(ABC):
    """Contract for configurable AI providers (Gemini, OpenAI, Claude, Local LLMs, Heuristic)."""

    @abstractmethod
    def analyze_text(self, text: str, context: Optional[Dict[str, Any]] = None) -> TextAnalysisResult:
        """Extract semantic meaning and entities from raw message text."""
        pass

    @abstractmethod
    def analyze_image(self, image_path: Path, context: Optional[Dict[str, Any]] = None) -> ImageAnalysisResult:
        """Perform OCR and visual analysis on image attachment."""
        pass

    @abstractmethod
    def analyze_voice(self, audio_path: Path, context: Optional[Dict[str, Any]] = None) -> VoiceAnalysisResult:
        """Perform speech-to-text transcription and audio analysis on voice note attachment."""
        pass
