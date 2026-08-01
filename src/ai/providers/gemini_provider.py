"""Gemini API provider implementation with structured JSON generation and heuristic fallback."""

import json
import os
import urllib.request
import urllib.error
import base64
from pathlib import Path
from typing import Dict, Any, Optional

from src.ai.providers.base_provider import BaseAIProvider
from src.ai.providers.heuristic_provider import HeuristicAIProvider
from src.models.entities import ExtractedEntities
from src.models.semantic_result import TextAnalysisResult, ImageAnalysisResult, VoiceAnalysisResult
from src.utils.logger import get_logger

logger = get_logger("GeminiAIProvider")


class GeminiAIProvider(BaseAIProvider):
    """Gemini API provider with automatic schema validation and fallback to heuristic provider."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.5-flash", timeout: int = 15):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model
        self.timeout = timeout
        self.fallback_provider = HeuristicAIProvider()

    def _call_gemini_api(self, prompt: str, image_bytes: Optional[bytes] = None, mime_type: str = "image/jpeg") -> Optional[Dict[str, Any]]:
        """Call Gemini REST API endpoint with structured JSON mode."""
        if not self.api_key:
            return None

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"

        contents = []

        if image_bytes:
            b64_data = base64.b64encode(image_bytes).decode("utf-8")
            contents.append({
                "parts": [
                    {"inline_data": {"mime_type": mime_type, "data": b64_data}},
                    {"text": prompt},
                ]
            })
        else:
            contents.append({"parts": [{"text": prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.1,
            },
        }

        try:
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=req_data, headers={"Content-Type": "application/json"})

            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                if response.status == 200:
                    res_body = response.read().decode("utf-8")
                    res_json = json.loads(res_body)
                    candidates = res_json.get("candidates", [])
                    if candidates and "content" in candidates[0]:
                        parts = candidates[0]["content"].get("parts", [])
                        if parts and "text" in parts[0]:
                            text_out = parts[0]["text"]
                            return json.loads(text_out)
        except Exception as e:
            logger.warning(f"Gemini API request failed or timed out: {str(e)}. Falling back to heuristic provider.")

        return None

    def analyze_text(self, text: str, context: Optional[Dict[str, Any]] = None) -> TextAnalysisResult:
        """Analyze text using Gemini API or fallback to HeuristicAIProvider."""
        if not self.api_key:
            return self.fallback_provider.analyze_text(text, context)

        prompt = f"""You are a Message Semantic Analyzer. Analyze this message text and return strict JSON.
Message: "{text}"

Extract:
- intent (string)
- topic (string)
- urgency_score (float 0.0 to 1.0)
- payment_request (boolean)
- event_info (boolean)
- promotion (boolean)
- greeting (boolean)
- reminder (boolean)
- business_update (boolean)
- spam_indicators (list of strings)
- scam_indicators (list of strings)
- forward_indicators (list of strings)
- call_to_action (string or null)
- entities (object with keys: people, organizations, locations, dates, times, phone_numbers, urls, money, reference_ids, keywords)
- confidence (float 0.0 to 1.0)
"""
        res = self._call_gemini_api(prompt)
        if res and isinstance(res, dict):
            try:
                ent_dict = res.get("entities", {})
                entities = ExtractedEntities.from_dict(ent_dict)
                return TextAnalysisResult(
                    intent=res.get("intent", "general_communication"),
                    topic=res.get("topic", "general"),
                    urgency_score=float(res.get("urgency_score", 0.0)),
                    payment_request=bool(res.get("payment_request", False)),
                    event_info=bool(res.get("event_info", False)),
                    promotion=bool(res.get("promotion", False)),
                    greeting=bool(res.get("greeting", False)),
                    reminder=bool(res.get("reminder", False)),
                    business_update=bool(res.get("business_update", False)),
                    spam_indicators=res.get("spam_indicators", []),
                    scam_indicators=res.get("scam_indicators", []),
                    forward_indicators=res.get("forward_indicators", []),
                    call_to_action=res.get("call_to_action"),
                    entities=entities,
                    raw_text=text,
                    confidence=float(res.get("confidence", 0.9)),
                )
            except Exception as parse_err:
                logger.warning(f"Error parsing Gemini response: {parse_err}. Using fallback.")

        return self.fallback_provider.analyze_text(text, context)

    def analyze_image(self, image_path: Path, context: Optional[Dict[str, Any]] = None) -> ImageAnalysisResult:
        """Analyze image using Gemini Vision API or fallback to HeuristicAIProvider."""
        img_path = Path(image_path)
        if not img_path.exists() or img_path.stat().st_size == 0 or not self.api_key:
            return self.fallback_provider.analyze_image(image_path, context)

        try:
            with open(img_path, "rb") as f:
                img_bytes = f.read()

            prompt = """Analyze this image and perform OCR. Return JSON with:
- extracted_text
- title
- description
- event_date
- venue
- payment_amount
- contact_numbers (list)
- links (list)
- organizations (list)
- risk_indicators (list)
- important_keywords (list)
- image_category (event_poster, ad, payment_screenshot, govt_notice, school_notice, apartment_notice, flyer, scam_poster, fake_qr, bank_msg, phishing, unknown)
- entities (object with people, organizations, locations, dates, times, phone_numbers, urls, money, reference_ids, keywords)
- confidence (float)
"""
            res = self._call_gemini_api(prompt, image_bytes=img_bytes, mime_type="image/jpeg")
            if res and isinstance(res, dict):
                entities = ExtractedEntities.from_dict(res.get("entities", {}))
                return ImageAnalysisResult(
                    ocr_status="success",
                    extracted_text=res.get("extracted_text", ""),
                    title=res.get("title"),
                    description=res.get("description"),
                    event_date=res.get("event_date"),
                    venue=res.get("venue"),
                    payment_amount=res.get("payment_amount"),
                    contact_numbers=res.get("contact_numbers", []),
                    links=res.get("links", []),
                    organizations=res.get("organizations", []),
                    risk_indicators=res.get("risk_indicators", []),
                    important_keywords=res.get("important_keywords", []),
                    entities=entities,
                    image_category=res.get("image_category", "unknown"),
                    confidence=float(res.get("confidence", 0.9)),
                )
        except Exception as e:
            logger.warning(f"Gemini image analysis failed: {e}. Falling back.")

        return self.fallback_provider.analyze_image(image_path, context)

    def analyze_voice(self, audio_path: Path, context: Optional[Dict[str, Any]] = None) -> VoiceAnalysisResult:
        """Analyze voice note using Gemini Audio API or fallback to HeuristicAIProvider."""
        return self.fallback_provider.analyze_voice(audio_path, context)
