"""Dataclasses defining structured output for individual analyzers and the unified semantic object."""

from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from src.models.entities import ExtractedEntities


@dataclass
class TextAnalysisResult:
    """Structured understanding extracted from raw message text."""

    intent: str = "general_communication"
    topic: str = "general"
    urgency_score: float = 0.0
    payment_request: bool = False
    event_info: bool = False
    promotion: bool = False
    greeting: bool = False
    reminder: bool = False
    business_update: bool = False
    spam_indicators: List[str] = field(default_factory=list)
    scam_indicators: List[str] = field(default_factory=list)
    forward_indicators: List[str] = field(default_factory=list)
    call_to_action: Optional[str] = None
    entities: ExtractedEntities = field(default_factory=ExtractedEntities)
    raw_text: str = ""
    confidence: float = 1.0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "intent": self.intent,
            "topic": self.topic,
            "urgency_score": round(self.urgency_score, 4),
            "payment_request": self.payment_request,
            "event_info": self.event_info,
            "promotion": self.promotion,
            "greeting": self.greeting,
            "reminder": self.reminder,
            "business_update": self.business_update,
            "spam_indicators": self.spam_indicators,
            "scam_indicators": self.scam_indicators,
            "forward_indicators": self.forward_indicators,
            "call_to_action": self.call_to_action,
            "entities": self.entities.to_dict(),
            "raw_text": self.raw_text,
            "confidence": round(self.confidence, 4),
        }


@dataclass
class ImageAnalysisResult:
    """Structured understanding extracted from image attachment via OCR and visual semantics."""

    ocr_status: str = "not_processed"  # success, file_not_found, no_text_found, corrupted, error
    extracted_text: str = ""
    title: Optional[str] = None
    description: Optional[str] = None
    event_date: Optional[str] = None
    venue: Optional[str] = None
    payment_amount: Optional[str] = None
    contact_numbers: List[str] = field(default_factory=list)
    links: List[str] = field(default_factory=list)
    organizations: List[str] = field(default_factory=list)
    risk_indicators: List[str] = field(default_factory=list)
    important_keywords: List[str] = field(default_factory=list)
    entities: ExtractedEntities = field(default_factory=ExtractedEntities)
    image_category: str = "unknown"  # event_poster, ad, payment_screenshot, govt_notice, school_notice, etc.
    confidence: float = 0.0
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ocr_status": self.ocr_status,
            "extracted_text": self.extracted_text,
            "title": self.title,
            "description": self.description,
            "event_date": self.event_date,
            "venue": self.venue,
            "payment_amount": self.payment_amount,
            "contact_numbers": self.contact_numbers,
            "links": self.links,
            "organizations": self.organizations,
            "risk_indicators": self.risk_indicators,
            "important_keywords": self.important_keywords,
            "entities": self.entities.to_dict(),
            "image_category": self.image_category,
            "confidence": round(self.confidence, 4),
            "error_message": self.error_message,
        }


@dataclass
class VoiceAnalysisResult:
    """Structured understanding extracted from voice note attachment via STT and acoustic/text semantics."""

    speech_status: str = "not_processed"  # success, file_not_found, failed, corrupted, error
    original_transcript: str = ""
    intent: str = "unknown"
    urgency: str = "low"  # low, medium, high, critical
    sentiment: str = "neutral"
    emotion: str = "neutral"
    payment_request: bool = False
    reminder: bool = False
    meeting_request: bool = False
    emergency: bool = False
    business_update: bool = False
    promotion: bool = False
    greeting: bool = False
    risk_indicators: List[str] = field(default_factory=list)
    entities: ExtractedEntities = field(default_factory=ExtractedEntities)
    confidence: float = 0.0
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "speech_status": self.speech_status,
            "original_transcript": self.original_transcript,
            "intent": self.intent,
            "urgency": self.urgency,
            "sentiment": self.sentiment,
            "emotion": self.emotion,
            "payment_request": self.payment_request,
            "reminder": self.reminder,
            "meeting_request": self.meeting_request,
            "emergency": self.emergency,
            "business_update": self.business_update,
            "promotion": self.promotion,
            "greeting": self.greeting,
            "risk_indicators": self.risk_indicators,
            "entities": self.entities.to_dict(),
            "confidence": round(self.confidence, 4),
            "error_message": self.error_message,
        }


@dataclass
class SemanticUnderstandingResult:
    """Unified normalized semantic object produced for every message across all modalities."""

    message_id: str
    conversation_type: str = "personal"
    media_type: str = "text"
    summary: str = ""
    detected_intent: str = "general_communication"
    detected_topics: List[str] = field(default_factory=list)
    urgency_score: float = 0.0
    risk_score: float = 0.0
    promotion_score: float = 0.0
    spam_score: float = 0.0
    scam_score: float = 0.0
    business_score: float = 0.0
    payment_score: float = 0.0
    event_score: float = 0.0
    greeting_score: float = 0.0
    confidence: float = 1.0
    suggested_message_type: str = "personal"  # personal, urgent, event, payment, business_update, promotion, greeting, forward, spam, scam, unknown
    detected_entities: ExtractedEntities = field(default_factory=ExtractedEntities)
    text_analysis: Optional[TextAnalysisResult] = None
    image_analysis: Optional[ImageAnalysisResult] = None
    voice_analysis: Optional[VoiceAnalysisResult] = None
    media_metadata: Dict[str, Any] = field(default_factory=dict)
    analyzer_used: str = "multimodal_pipeline"
    execution_time_ms: float = 0.0
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result into a complete JSON serializable representation."""
        return {
            "message_id": self.message_id,
            "conversation_type": self.conversation_type,
            "media_type": self.media_type,
            "summary": self.summary,
            "detected_intent": self.detected_intent,
            "detected_topics": self.detected_topics,
            "scores": {
                "urgency_score": round(self.urgency_score, 4),
                "risk_score": round(self.risk_score, 4),
                "promotion_score": round(self.promotion_score, 4),
                "spam_score": round(self.spam_score, 4),
                "scam_score": round(self.scam_score, 4),
                "business_score": round(self.business_score, 4),
                "payment_score": round(self.payment_score, 4),
                "event_score": round(self.event_score, 4),
                "greeting_score": round(self.greeting_score, 4),
            },
            "confidence": round(self.confidence, 4),
            "suggested_message_type": self.suggested_message_type,
            "detected_entities": self.detected_entities.to_dict(),
            "text_analysis": self.text_analysis.to_dict() if self.text_analysis else None,
            "image_analysis": self.image_analysis.to_dict() if self.image_analysis else None,
            "voice_analysis": self.voice_analysis.to_dict() if self.voice_analysis else None,
            "media_metadata": self.media_metadata,
            "analyzer_used": self.analyzer_used,
            "execution_time_ms": round(self.execution_time_ms, 2),
            "warnings": self.warnings,
            "errors": self.errors,
        }
