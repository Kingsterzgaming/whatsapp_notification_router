"""Image Analyzer service performing OCR and visual message understanding on image attachments."""

from pathlib import Path
from typing import Dict, Any, Optional

from src.services.base import BaseService
from src.ai.providers.base_provider import BaseAIProvider
from src.ai.providers.factory import get_ai_provider
from src.models.semantic_result import ImageAnalysisResult
from src.context.message_context import MessageContext
from src.utils.logger import get_logger

logger = get_logger("ImageAnalyzer")


class ImageAnalyzer(BaseService):
    """Service performing OCR and visual semantic analysis on image attachments."""

    def __init__(self, ai_provider: Optional[BaseAIProvider] = None):
        self.ai_provider = ai_provider or get_ai_provider()
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize service resources."""
        self._is_initialized = True
        logger.info(f"ImageAnalyzer initialized with provider {self.ai_provider.__class__.__name__}")

    def status(self) -> Dict[str, Any]:
        """Return operational health status."""
        return {
            "service": "ImageAnalyzer",
            "initialized": self._is_initialized,
            "provider": self.ai_provider.__class__.__name__,
        }

    def analyze_message_image(
        self, image_path: Path, message_context: Optional[MessageContext] = None
    ) -> ImageAnalysisResult:
        """Perform OCR and visual analysis on an image file."""
        if not self._is_initialized:
            self.initialize()

        img_path = Path(image_path)
        context_dict = message_context.to_dict() if message_context else {}

        if not img_path.exists():
            logger.warning(f"Image file does not exist on disk: {img_path}")
            return ImageAnalysisResult(
                ocr_status="file_not_found",
                error_message=f"Image file '{img_path}' missing from storage.",
                confidence=0.0,
            )

        try:
            logger.debug(f"Executing Image OCR and visual analysis for: {img_path}")
            result = self.ai_provider.analyze_image(img_path, context_dict)
            logger.info(f"Image OCR complete for {img_path.name}. OCR Status: {result.ocr_status}")
            return result
        except Exception as e:
            logger.error(f"Error during image analysis for '{img_path}': {str(e)}")
            return ImageAnalysisResult(
                ocr_status="error",
                error_message=f"Image analysis error: {str(e)}",
                confidence=0.0,
            )
