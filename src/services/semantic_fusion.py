"""Semantic Fusion Engine merging multimodal outputs into a normalized semantic object."""

from typing import Dict, Any, List, Optional

from src.services.base import BaseService
from src.context.message_context import MessageContext
from src.models.entities import ExtractedEntities
from src.models.semantic_result import (
    TextAnalysisResult,
    ImageAnalysisResult,
    VoiceAnalysisResult,
    SemanticUnderstandingResult,
)
from src.utils.logger import get_logger

logger = get_logger("SemanticFusionEngine")


class SemanticFusionEngine(BaseService):
    """Engine merging text, image OCR, and voice transcription outputs into a single normalized representation."""

    def __init__(self):
        self._is_initialized = False

    def initialize(self) -> None:
        """Initialize fusion engine."""
        self._is_initialized = True
        logger.info("SemanticFusionEngine initialized.")

    def status(self) -> Dict[str, Any]:
        """Return operational health status."""
        return {
            "service": "SemanticFusionEngine",
            "initialized": self._is_initialized,
        }

    def fuse(
        self,
        message_context: MessageContext,
        text_result: TextAnalysisResult,
        image_result: Optional[ImageAnalysisResult] = None,
        voice_result: Optional[VoiceAnalysisResult] = None,
    ) -> SemanticUnderstandingResult:
        """Merge text, image, and voice analysis results into a single normalized SemanticUnderstandingResult."""
        if not self._is_initialized:
            self.initialize()

        msg = message_context.message

        # Merge extracted entities across all active modalities
        entities = text_result.entities
        if image_result and image_result.entities:
            entities = entities.merge(image_result.entities)
        if voice_result and voice_result.entities:
            entities = entities.merge(voice_result.entities)

        # Calculate modality scores
        urgency_score = text_result.urgency_score
        if voice_result:
            if voice_result.urgency in ("critical", "high"):
                urgency_score = max(urgency_score, 0.8)
            elif voice_result.urgency == "medium":
                urgency_score = max(urgency_score, 0.5)

        payment_score = 1.0 if (
            text_result.payment_request
            or (image_result and (image_result.payment_amount or image_result.image_category == "payment_screenshot"))
            or (voice_result and voice_result.payment_request)
        ) else 0.0

        event_score = 1.0 if (
            text_result.event_info
            or (image_result and (image_result.event_date or image_result.image_category == "event_poster"))
            or (voice_result and voice_result.meeting_request)
        ) else 0.0

        promotion_score = 1.0 if (
            text_result.promotion
            or (image_result and image_result.image_category in ("ad", "business_flyer"))
            or (voice_result and voice_result.promotion)
        ) else 0.0

        greeting_score = 1.0 if (
            text_result.greeting
            or (voice_result and voice_result.greeting)
        ) else 0.0

        business_score = 1.0 if (
            msg.conversation_type == "business"
            or text_result.business_update
            or (message_context.business is not None)
            or (voice_result and voice_result.business_update)
        ) else 0.0

        # Spam & Scam scoring
        spam_count = len(text_result.spam_indicators)
        if image_result and image_result.ocr_status == "success":
            spam_count += len(image_result.risk_indicators)
        spam_score = min(1.0, spam_count * 0.4)

        # Forward indicators
        fwd_count = getattr(msg, "forwarded_count", 0) or 0
        if fwd_count >= 5 or len(text_result.forward_indicators) > 0:
            spam_score = max(spam_score, 0.6)

        scam_count = len(text_result.scam_indicators)
        if image_result and image_result.image_category == "phishing":
            scam_count += 2
        scam_score = min(1.0, scam_count * 0.5)

        risk_score = max(scam_score, spam_score)

        # Category suggestion
        suggested_type = self._suggest_message_type(
            msg=msg,
            text_result=text_result,
            scam_score=scam_score,
            spam_score=spam_score,
            urgency_score=urgency_score,
            payment_score=payment_score,
            event_score=event_score,
            promotion_score=promotion_score,
            business_score=business_score,
            greeting_score=greeting_score,
        )

        # Build summary
        summary_parts = []
        if text_result.raw_text:
            summary_parts.append(text_result.raw_text[:120].strip())
        if image_result and image_result.extracted_text and image_result.ocr_status == "success":
            summary_parts.append(f"[Image OCR: {image_result.extracted_text[:80].strip()}]")
        if voice_result and voice_result.original_transcript and voice_result.speech_status == "success":
            summary_parts.append(f"[Voice Transcript: {voice_result.original_transcript[:80].strip()}]")

        summary = " | ".join(summary_parts) if summary_parts else "No textual content extracted."

        # Confidence calculation
        conf_list = [text_result.confidence]
        if image_result and image_result.ocr_status != "not_processed":
            conf_list.append(image_result.confidence)
        if voice_result and voice_result.speech_status != "not_processed":
            conf_list.append(voice_result.confidence)
        confidence = sum(conf_list) / len(conf_list)

        # Collect topics
        topics = [text_result.topic]
        if image_result and image_result.image_category != "unknown":
            topics.append(image_result.image_category)
        if voice_result and voice_result.intent != "unknown":
            topics.append(voice_result.intent)
        topics = list(set(topics))

        # Collect warnings / errors
        warnings = []
        errors = []
        if image_result and image_result.error_message:
            warnings.append(image_result.error_message)
        if voice_result and voice_result.error_message:
            warnings.append(voice_result.error_message)

        return SemanticUnderstandingResult(
            message_id=msg.message_id,
            conversation_type=msg.conversation_type,
            media_type=msg.media_type or "text",
            summary=summary,
            detected_intent=text_result.intent,
            detected_topics=topics,
            urgency_score=urgency_score,
            risk_score=risk_score,
            promotion_score=promotion_score,
            spam_score=spam_score,
            scam_score=scam_score,
            business_score=business_score,
            payment_score=payment_score,
            event_score=event_score,
            greeting_score=greeting_score,
            confidence=confidence,
            suggested_message_type=suggested_type,
            detected_entities=entities,
            text_analysis=text_result,
            image_analysis=image_result,
            voice_analysis=voice_result,
            media_metadata=message_context.media_info or {},
            analyzer_used="multimodal_fusion_engine",
            warnings=warnings,
            errors=errors,
        )

    def _suggest_message_type(
        self,
        msg: Any,
        text_result: TextAnalysisResult,
        scam_score: float,
        spam_score: float,
        urgency_score: float,
        payment_score: float,
        event_score: float,
        promotion_score: float,
        business_score: float,
        greeting_score: float,
    ) -> str:
        """Suggest candidate message classification label based purely on semantic features."""
        fwd_count = getattr(msg, "forwarded_count", 0) or 0

        if scam_score > 0.4:
            return "scam"
        if spam_score > 0.4:
            return "spam"
        if fwd_count >= 5 or len(text_result.forward_indicators) > 0:
            return "forward"
        if urgency_score > 0.6:
            return "urgent"
        if payment_score > 0.5:
            return "payment"
        if event_score > 0.5:
            return "event"
        if promotion_score > 0.5:
            return "promotion"
        if business_score > 0.5:
            return "business_update"
        if greeting_score > 0.5 and len(text_result.raw_text) < 40:
            return "greeting"
        if msg.conversation_type in ("personal", "group"):
            return "personal"

        return "unknown"
