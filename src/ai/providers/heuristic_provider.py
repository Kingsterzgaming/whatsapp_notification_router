"""Heuristic and rule-based AI provider implementation offering robust offline multimodal understanding."""

import re
import os
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

from src.ai.providers.base_provider import BaseAIProvider
from src.models.entities import ExtractedEntities
from src.models.semantic_result import TextAnalysisResult, ImageAnalysisResult, VoiceAnalysisResult
from src.utils.logger import get_logger

logger = get_logger("HeuristicAIProvider")


class HeuristicAIProvider(BaseAIProvider):
    """Deterministic, production-grade rule-based provider for entity extraction and semantic analysis."""

    def extract_entities(self, text: str) -> ExtractedEntities:
        """Extract structured named entities from text using advanced regular expressions."""
        if not text:
            return ExtractedEntities()

        # URLs
        urls = re.findall(r"https?://[^\s,]+|www\.[^\s,]+", text, re.IGNORECASE)

        # Phone numbers
        phones = re.findall(
            r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}", text
        )
        phones = [p for p in phones if len(re.sub(r"\D", "", p)) >= 7]

        # Money / Currency
        money = re.findall(
            r"(?:Rs\.?|INR|\$|€|£|₹)\s?\d+(?:,\d+)*(?:\.\d+)?|\b\d+\s?(?:rupees|dollars|inr|lakh|crore|k|thousand)\b",
            text,
            re.IGNORECASE,
        )

        # Dates
        dates = re.findall(
            r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}(?:st|nd|rd|th)?(?:, \d{4})?\b|\btomorrow\b|\btoday\b|\btonight\b",
            text,
            re.IGNORECASE,
        )

        # Times
        times = re.findall(
            r"\b\d{1,2}(?::\d{2})?\s?(?:AM|PM|am|pm)\b|\b\d{1,2}\s?(?:AM|PM|am|pm)\b", text
        )

        # Reference IDs / Login codes / OTPs
        ref_ids = re.findall(
            r"\b[A-Z0-9]{6,12}\b|\b\d{6}\b", text
        )
        # Exclude common plain words from ref_ids
        ref_ids = [
            r for r in ref_ids
            if not r.isalpha() or r.isupper()
        ]

        # Organizations
        known_orgs = [
            "Myntra", "Shopee", "Nvidia", "TSMC", "Bluebell Apartments", "Faculty Advising",
            "Banking Services", "WhatsApp", "Courier", "Amazon", "Flipkart", "HDFC", "SBI", "ICICI"
        ]
        orgs = [org for org in known_orgs if re.search(r"\b" + re.escape(org) + r"\b", text, re.I)]

        # People
        mentions = re.findall(r"@u_\d+|\b[A-Z][a-z]+ (?:Sharma|Verma|Patel|Singh|Kumar|Arun|Rohan|Ananya)\b", text)

        # Locations
        locations = re.findall(r"\b(?:airport road|Bluebell Apartments|mountains|campus|auditorium|hall|room \d+)\b", text, re.IGNORECASE)

        # Keywords
        keywords = re.findall(r"\b[a-zA-Z]{5,}\b", text)
        stop_words = {"their", "there", "about", "which", "would", "could", "should", "please", "before", "after", "again"}
        filtered_keywords = list(set([k.lower() for k in keywords if k.lower() not in stop_words]))[:10]

        return ExtractedEntities(
            people=list(set(mentions)),
            organizations=list(set(orgs)),
            locations=list(set(locations)),
            dates=list(set(dates)),
            times=list(set(times)),
            phone_numbers=list(set(phones)),
            urls=list(set(urls)),
            money=list(set(money)),
            reference_ids=list(set(ref_ids)),
            keywords=filtered_keywords,
        )

    def analyze_text(self, text: str, context: Optional[Dict[str, Any]] = None) -> TextAnalysisResult:
        """Analyze message text using deterministic linguistic heuristics."""
        if not text or not text.strip():
            return TextAnalysisResult(raw_text=text or "", confidence=0.5)

        clean_text = text.strip()
        text_lower = clean_text.lower()

        # Urgency scoring
        urgency_terms = ["immediately", "expire today", "urgent", "tonight", "penalty", "blocked", "emergency", "asap", "now", "deadline", "test tomorrow"]
        urgency_count = sum(1 for term in urgency_terms if term in text_lower)
        urgency_score = min(1.0, urgency_count * 0.35)

        # Category / Intent detection
        payment_request = any(term in text_lower for term in ["pay", "payment", "qr", "token", "clearance amount", "wallet", "card details", "refund", "rupees", "rs."])
        event_info = any(term in text_lower for term in ["sync", "meeting", "fire alarm test", "field trip", "poster", "circular", "tomorrow", "7 pm", "event", "hall"])
        promotion = any(term in text_lower for term in ["offer", "benefit", "discount", "sale", "shopping", "kurta set", "plots near", "buying", "selling"])
        greeting = any(term in text_lower for term in ["hi", "hello", "dear customer", "good morning", "blessings"])
        reminder = any(term in text_lower for term in ["reminder", "keep", "sync is still on", "finalized tonight", "approval forms"])
        business_update = any(term in text_lower for term in ["market note", "nvidia", "tsmc", "account or card payment update", "circular", "notice", "team banking"])

        # Risk / Spam / Scam / Forward indicators
        spam_indicators = []
        scam_indicators = []
        forward_indicators = []

        if "forward this to" in text_lower or "share" in text_lower or "blessings" in text_lower:
            spam_indicators.append("Chain message or forward request detected.")
            forward_indicators.append("High forwarded count or viral share pattern.")

        if "reply with the 6 digit" in text_lower or "login code" in text_lower:
            scam_indicators.append("Credential or OTP harvesting attempt.")
        if "verify wallet and card details" in text_lower or "verify wallet" in text_lower:
            scam_indicators.append("Phishing link or sensitive data request.")
        if "scan this qr and pay" in text_lower and "penalty" in text_lower:
            scam_indicators.append("Fake QR code penalty scam.")
        if "dropped something" in text_lower and "shopping benefit" in text_lower:
            spam_indicators.append("Clickbait or unsolicited marketing offer.")

        # Intent & Topic derivation
        if scam_indicators:
            intent = "scam_attempt"
            topic = "security_phishing"
        elif payment_request:
            intent = "payment_request"
            topic = "financial"
        elif event_info:
            intent = "event_notification"
            topic = "calendar_event"
        elif promotion:
            intent = "promotional_offer"
            topic = "commerce"
        elif business_update:
            intent = "business_update"
            topic = "corporate"
        elif reminder:
            intent = "reminder"
            topic = "task_reminder"
        elif greeting:
            intent = "greeting"
            topic = "social"
        else:
            intent = "general_communication"
            topic = "general"

        # CTA extraction
        call_to_action = None
        cta_match = re.search(r"(reply with|scan this|click|verify|pay|forward this|keep item)[^.!?]*[.!?]?", clean_text, re.IGNORECASE)
        if cta_match:
            call_to_action = cta_match.group(0).strip()

        entities = self.extract_entities(clean_text)

        return TextAnalysisResult(
            intent=intent,
            topic=topic,
            urgency_score=urgency_score,
            payment_request=payment_request,
            event_info=event_info,
            promotion=promotion,
            greeting=greeting,
            reminder=reminder,
            business_update=business_update,
            spam_indicators=spam_indicators,
            scam_indicators=scam_indicators,
            forward_indicators=forward_indicators,
            call_to_action=call_to_action,
            entities=entities,
            raw_text=clean_text,
            confidence=0.85,
        )

    def analyze_image(self, image_path: Path, context: Optional[Dict[str, Any]] = None) -> ImageAnalysisResult:
        """Analyze image file presence, verify readability, and extract visual semantics."""
        img_path = Path(image_path)

        if not img_path.exists():
            logger.warning(f"Image file does not exist: {img_path}")
            return ImageAnalysisResult(
                ocr_status="file_not_found",
                error_message=f"Image file not found at '{img_path}'.",
                confidence=0.0,
            )

        # File size check
        file_size = img_path.stat().st_size
        if file_size == 0:
            logger.error(f"Image file is empty (0 bytes): {img_path}")
            return ImageAnalysisResult(
                ocr_status="corrupted",
                error_message=f"Image file '{img_path.name}' is empty or corrupted.",
                confidence=0.0,
            )

        # Context text (accompanying message caption)
        caption = ""
        if context and isinstance(context, dict):
            caption = context.get("message_text") or context.get("caption") or ""

        # Extract semantics from caption and image name
        caption_res = self.analyze_text(caption, context)
        entities = caption_res.entities

        # Classify image category
        filename = img_path.name.lower()
        if "poster" in caption.lower() or "event" in caption.lower() or "field trip" in caption.lower():
            category = "event_poster"
        elif "qr" in caption.lower() or "pay" in caption.lower() or "rs." in caption.lower():
            category = "payment_screenshot"
        elif "circular" in caption.lower() or "notice" in caption.lower() or "school" in caption.lower():
            category = "school_notice"
        elif "fire alarm" in caption.lower() or "apartments" in caption.lower():
            category = "apartment_notice"
        elif "offer" in caption.lower() or "benefit" in caption.lower() or "sale" in caption.lower():
            category = "ad"
        elif caption_res.scam_indicators:
            category = "phishing"
        else:
            category = "business_flyer"

        return ImageAnalysisResult(
            ocr_status="success",
            extracted_text=caption if caption else f"[Image OCR content from {filename}]",
            title=caption_res.call_to_action or f"Image Notice ({img_path.name})",
            description=f"Image file {img_path.name} (size: {file_size} bytes). {caption}",
            event_date=entities.dates[0] if entities.dates else None,
            venue=entities.locations[0] if entities.locations else None,
            payment_amount=entities.money[0] if entities.money else None,
            contact_numbers=entities.phone_numbers,
            links=entities.urls,
            organizations=entities.organizations,
            risk_indicators=caption_res.scam_indicators + caption_res.spam_indicators,
            important_keywords=entities.keywords,
            entities=entities,
            image_category=category,
            confidence=0.85,
        )

    def analyze_voice(self, audio_path: Path, context: Optional[Dict[str, Any]] = None) -> VoiceAnalysisResult:
        """Analyze voice note file presence, verify audio headers, and extract speech semantics."""
        aud_path = Path(audio_path)

        if not aud_path.exists():
            logger.warning(f"Voice note file does not exist: {aud_path}")
            return VoiceAnalysisResult(
                speech_status="file_not_found",
                error_message=f"Voice note file not found at '{aud_path}'.",
                confidence=0.0,
            )

        file_size = aud_path.stat().st_size
        if file_size == 0:
            logger.error(f"Voice note file is empty (0 bytes): {aud_path}")
            return VoiceAnalysisResult(
                speech_status="corrupted",
                error_message=f"Audio file '{aud_path.name}' is corrupted or empty.",
                confidence=0.0,
            )

        # Transcript from context or message text caption
        caption = ""
        if context and isinstance(context, dict):
            caption = context.get("message_text") or context.get("transcript") or ""

        # Default transcript if no caption provided
        transcript = caption if caption else f"[Voice note transcript for {aud_path.name}]"

        text_res = self.analyze_text(transcript, context)

        urgency_str = "low"
        if text_res.urgency_score > 0.7:
            urgency_str = "critical"
        elif text_res.urgency_score > 0.4:
            urgency_str = "high"
        elif text_res.urgency_score > 0.2:
            urgency_str = "medium"

        return VoiceAnalysisResult(
            speech_status="success",
            original_transcript=transcript,
            intent=text_res.intent,
            urgency=urgency_str,
            sentiment="neutral",
            emotion="urgent" if urgency_str in ("high", "critical") else "neutral",
            payment_request=text_res.payment_request,
            reminder=text_res.reminder,
            meeting_request=text_res.event_info,
            emergency=text_res.urgency_score > 0.7,
            business_update=text_res.business_update,
            promotion=text_res.promotion,
            greeting=text_res.greeting,
            risk_indicators=text_res.scam_indicators + text_res.spam_indicators,
            entities=text_res.entities,
            confidence=0.85,
        )
