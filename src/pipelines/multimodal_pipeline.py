"""Multimodal Understanding Pipeline orchestrating media routing, analysis, and semantic fusion."""

import time
from pathlib import Path
from typing import Dict, Any, Optional

from src.pipelines.base import BasePipeline
from src.context.message_context import MessageContext
from src.services.text_analyzer import TextAnalyzer
from src.services.image_analyzer import ImageAnalyzer
from src.services.voice_analyzer import VoiceAnalyzer
from src.services.semantic_fusion import SemanticFusionEngine
from src.models.semantic_result import (
    TextAnalysisResult,
    ImageAnalysisResult,
    VoiceAnalysisResult,
    SemanticUnderstandingResult,
)
from src.ai.providers.base_provider import BaseAIProvider
from src.ai.providers.factory import get_ai_provider
from src.utils.logger import get_logger

logger = get_logger("MultimodalUnderstandingPipeline")


class MultimodalUnderstandingPipeline(BasePipeline):
    """Production pipeline producing a single normalized SemanticUnderstandingResult for any incoming message context."""

    def __init__(self, ai_provider: Optional[BaseAIProvider] = None):
        self.ai_provider = ai_provider or get_ai_provider()
        self.text_analyzer = TextAnalyzer(ai_provider=self.ai_provider)
        self.image_analyzer = ImageAnalyzer(ai_provider=self.ai_provider)
        self.voice_analyzer = VoiceAnalyzer(ai_provider=self.ai_provider)
        self.fusion_engine = SemanticFusionEngine()
        self._config: Dict[str, Any] = {}
        self._execution_stats: Dict[str, Any] = {}

        # Initialize stages
        self.text_analyzer.initialize()
        self.image_analyzer.initialize()
        self.voice_analyzer.initialize()
        self.fusion_engine.initialize()

    def configure(self, config: Dict[str, Any]) -> None:
        """Configure pipeline stages and options."""
        self._config = config or {}
        logger.info(f"MultimodalUnderstandingPipeline configured with keys: {list(self._config.keys())}")

    def get_status(self) -> Dict[str, Any]:
        """Retrieve execution metrics and component health status."""
        return {
            "pipeline": "MultimodalUnderstandingPipeline",
            "provider": self.ai_provider.__class__.__name__,
            "text_analyzer": self.text_analyzer.status(),
            "image_analyzer": self.image_analyzer.status(),
            "voice_analyzer": self.voice_analyzer.status(),
            "fusion_engine": self.fusion_engine.status(),
            "last_execution_stats": self._execution_stats,
        }

    def process_context(self, context: MessageContext) -> SemanticUnderstandingResult:
        """Process a MessageContext through Media Router -> Analyzers -> Semantic Fusion."""
        start_time = time.time()

        if not context or not context.message:
            raise ValueError("MessageContext and MessageRecord must not be None")

        msg = context.message
        media_type = (msg.media_type or "").strip().lower()

        text_result: Optional[TextAnalysisResult] = None
        image_result: Optional[ImageAnalysisResult] = None
        voice_result: Optional[VoiceAnalysisResult] = None

        ocr_status = "N/A"
        speech_status = "N/A"
        analyzers_used = []

        # Step 1: Text Analysis (Always executed for message text / caption)
        analyzers_used.append("TextAnalyzer")
        text_content = msg.message_text or ""
        text_result = self.text_analyzer.analyze_message_text(text_content, context)

        # Step 2: Media Router
        if media_type == "image":
            analyzers_used.append("ImageAnalyzer")
            image_path = self._resolve_media_path(context, "images")
            image_result = self.image_analyzer.analyze_message_image(image_path, context)
            ocr_status = image_result.ocr_status

        elif media_type in ("voice", "audio"):
            analyzers_used.append("VoiceAnalyzer")
            audio_path = self._resolve_media_path(context, "audio")
            voice_result = self.voice_analyzer.analyze_message_voice(audio_path, context)
            speech_status = voice_result.speech_status

        # Step 3: Semantic Fusion
        final_result = self.fusion_engine.fuse(
            message_context=context,
            text_result=text_result,
            image_result=image_result,
            voice_result=voice_result,
        )

        elapsed_ms = (time.time() - start_time) * 1000.0
        final_result.execution_time_ms = elapsed_ms
        final_result.analyzer_used = "+".join(analyzers_used)

        # Detailed Logging as required by Task 9
        entities_dict = final_result.detected_entities.to_dict()
        total_entities_count = sum(len(v) for v in entities_dict.values())

        logger.info(
            f"Message [{msg.message_id}] Processed in {elapsed_ms:.2f}ms | "
            f"Media: '{media_type or 'text'}' | Analyzers: {final_result.analyzer_used} | "
            f"OCR Status: {ocr_status} | Speech Status: {speech_status} | "
            f"Entities Found: {total_entities_count} | Suggested Type: '{final_result.suggested_message_type}' | "
            f"Confidence: {final_result.confidence:.2f}"
        )

        if final_result.warnings:
            logger.warning(f"Message [{msg.message_id}] Warnings: {final_result.warnings}")

        if final_result.errors:
            logger.error(f"Message [{msg.message_id}] Errors: {final_result.errors}")

        self._execution_stats = {
            "last_message_id": msg.message_id,
            "media_type": media_type,
            "execution_time_ms": elapsed_ms,
            "ocr_status": ocr_status,
            "speech_status": speech_status,
            "suggested_message_type": final_result.suggested_message_type,
        }

        return final_result

    def run(self, input_data: Optional[Any] = None) -> Dict[str, Any]:
        """Execute pipeline sequence adhering to BasePipeline contract."""
        if isinstance(input_data, MessageContext):
            result = self.process_context(input_data)
            return result.to_dict()
        elif isinstance(input_data, dict) and "message_context" in input_data:
            result = self.process_context(input_data["message_context"])
            return result.to_dict()
        else:
            raise ValueError("Pipeline input_data must be a MessageContext or contain 'message_context'")

    def _resolve_media_path(self, context: MessageContext, subfolder: str) -> Path:
        """Helper resolving absolute file path for attached media."""
        if context.media_info and context.media_info.get("file_path"):
            path = Path(context.media_info["file_path"])
            if path.is_absolute():
                return path
            return (Path.cwd() / "dataset" / path).resolve()

        msg = context.message
        media_id = msg.media_id or ""
        ext = ".jpg" if subfolder == "images" else ".mp3"
        return (Path.cwd() / "dataset" / "media" / subfolder / f"{media_id}{ext}").resolve()
