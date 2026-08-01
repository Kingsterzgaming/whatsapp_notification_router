"""Comprehensive unit test suite for Step 2 Multimodal Message Understanding Pipeline."""

import unittest
from pathlib import Path

from src.config.settings import get_settings
from src.cache.dataset_cache import DatasetCache
from src.context.context_builder import ContextBuilder
from src.models.entities import Entity, ExtractedEntities
from src.models.semantic_result import (
    TextAnalysisResult,
    ImageAnalysisResult,
    VoiceAnalysisResult,
    SemanticUnderstandingResult,
)
from src.ai.providers.heuristic_provider import HeuristicAIProvider
from src.ai.providers.gemini_provider import GeminiAIProvider
from src.ai.providers.factory import get_ai_provider
from src.services.text_analyzer import TextAnalyzer
from src.services.image_analyzer import ImageAnalyzer
from src.services.voice_analyzer import VoiceAnalyzer
from src.services.semantic_fusion import SemanticFusionEngine
from src.pipelines.multimodal_pipeline import MultimodalUnderstandingPipeline


class TestExtractedEntitiesAndModels(unittest.TestCase):
    """Test entity model operations, merging, and JSON serialization."""

    def test_entity_creation_and_dict(self):
        ent = Entity(name="Shopee", entity_type="ORGANIZATION", value="Shopee India")
        d = ent.to_dict()
        self.assertEqual(d["name"], "Shopee")
        self.assertEqual(d["entity_type"], "ORGANIZATION")

    def test_extracted_entities_merge_and_deduplication(self):
        e1 = ExtractedEntities(
            people=["Arun", "Rohan"],
            organizations=["Shopee"],
            money=["Rs. 500"],
            phone_numbers=["+919876543210"],
        )
        e2 = ExtractedEntities(
            people=["Rohan", "Ananya"],
            organizations=["Myntra"],
            money=["Rs. 500", "Rs. 1000"],
            urls=["https://example.com"],
        )
        merged = e1.merge(e2)

        self.assertEqual(len(merged.people), 3)
        self.assertIn("Arun", merged.people)
        self.assertIn("Ananya", merged.people)
        self.assertEqual(len(merged.organizations), 2)
        self.assertEqual(len(merged.money), 2)
        self.assertEqual(len(merged.urls), 1)

    def test_semantic_models_to_dict(self):
        txt_res = TextAnalysisResult(intent="payment_request", urgency_score=0.8)
        d = txt_res.to_dict()
        self.assertEqual(d["intent"], "payment_request")
        self.assertEqual(d["urgency_score"], 0.8)

        img_res = ImageAnalysisResult(ocr_status="success", image_category="event_poster")
        d_img = img_res.to_dict()
        self.assertEqual(d_img["ocr_status"], "success")

        voice_res = VoiceAnalysisResult(speech_status="success", urgency="high")
        d_voice = voice_res.to_dict()
        self.assertEqual(d_voice["speech_status"], "success")


class TestHeuristicAIProvider(unittest.TestCase):
    """Test deterministic NLP heuristic provider for text, image, and voice analysis."""

    def setUp(self):
        self.provider = HeuristicAIProvider()

    def test_text_analysis_scam(self):
        text = "Your workspace access will expire today. Reply with the 6 digit login code 849201 immediately."
        res = self.provider.analyze_text(text)
        self.assertEqual(res.intent, "scam_attempt")
        self.assertGreater(res.urgency_score, 0.5)
        self.assertTrue(len(res.scam_indicators) > 0)
        self.assertIn("849201", res.entities.reference_ids)


    def test_text_analysis_payment(self):
        text = "Admin notice: penalty list is being finalized tonight. Scan this QR and pay Rs 500 immediately."
        res = self.provider.analyze_text(text)
        self.assertTrue(res.payment_request)
        self.assertEqual(res.intent, "scam_attempt")  # penalty + scan QR scam pattern
        self.assertTrue(len(res.entities.money) > 0)

    def test_image_analysis_missing_file(self):
        missing_path = Path("dataset/media/images/non_existent.jpg")
        res = self.provider.analyze_image(missing_path)
        self.assertEqual(res.ocr_status, "file_not_found")
        self.assertEqual(res.confidence, 0.0)

    def test_image_analysis_valid_file(self):
        settings = get_settings()
        img_path = settings.dataset_dir / "media" / "images" / "img_001.jpg"
        if img_path.exists():
            res = self.provider.analyze_image(img_path, context={"message_text": "Field trip poster for tomorrow."})
            self.assertEqual(res.ocr_status, "success")
            self.assertEqual(res.image_category, "event_poster")

    def test_voice_analysis_valid_file(self):
        settings = get_settings()
        aud_path = settings.dataset_dir / "media" / "audio" / "vn_001.mp3"
        if aud_path.exists():
            res = self.provider.analyze_voice(aud_path, context={"message_text": "Meeting reminder for 5 PM."})
            self.assertEqual(res.speech_status, "success")


class TestServiceLayer(unittest.TestCase):
    """Test Service layer components: TextAnalyzer, ImageAnalyzer, VoiceAnalyzer, SemanticFusionEngine."""

    def setUp(self):
        self.provider = get_ai_provider("heuristic")
        self.text_analyzer = TextAnalyzer(ai_provider=self.provider)
        self.image_analyzer = ImageAnalyzer(ai_provider=self.provider)
        self.voice_analyzer = VoiceAnalyzer(ai_provider=self.provider)
        self.fusion_engine = SemanticFusionEngine()

        self.text_analyzer.initialize()
        self.image_analyzer.initialize()
        self.voice_analyzer.initialize()
        self.fusion_engine.initialize()

    def test_service_status(self):
        self.assertTrue(self.text_analyzer.status()["initialized"])
        self.assertTrue(self.image_analyzer.status()["initialized"])
        self.assertTrue(self.voice_analyzer.status()["initialized"])
        self.assertTrue(self.fusion_engine.status()["initialized"])

    def test_text_analyzer_output(self):
        res = self.text_analyzer.analyze_message_text("Hi, good morning!")
        self.assertTrue(res.greeting)
        self.assertEqual(res.intent, "greeting")


class TestMultimodalUnderstandingPipeline(unittest.TestCase):
    """Test full MultimodalUnderstandingPipeline on real dataset context objects."""

    @classmethod
    def setUpClass(cls):
        cls.settings = get_settings()
        cls.cache = DatasetCache(cls.settings.dataset_dir)
        cls.cache.load_all()
        cls.builder = ContextBuilder(cls.cache)
        cls.contexts = cls.builder.build_all_contexts()
        cls.pipeline = MultimodalUnderstandingPipeline()


    def test_pipeline_status(self):
        status = self.pipeline.get_status()
        self.assertEqual(status["pipeline"], "MultimodalUnderstandingPipeline")

    def test_process_text_message(self):
        # Find a text message
        text_ctx = next(c for c in self.contexts if not c.message.media_type)
        res = self.pipeline.process_context(text_ctx)

        self.assertIsInstance(res, SemanticUnderstandingResult)
        self.assertEqual(res.message_id, text_ctx.message.message_id)
        self.assertIn("TextAnalyzer", res.analyzer_used)
        self.assertIsInstance(res.urgency_score, float)
        self.assertIsInstance(res.suggested_message_type, str)

    def test_process_image_message(self):
        # Find an image message
        img_ctx = next((c for c in self.contexts if c.message.media_type == "image"), None)
        if img_ctx:
            res = self.pipeline.process_context(img_ctx)
            self.assertIsInstance(res, SemanticUnderstandingResult)
            self.assertIn("ImageAnalyzer", res.analyzer_used)
            self.assertIsNotNone(res.image_analysis)

    def test_process_voice_message(self):
        # Find a voice message
        voice_ctx = next((c for c in self.contexts if c.message.media_type == "voice"), None)
        if voice_ctx:
            res = self.pipeline.process_context(voice_ctx)
            self.assertIsInstance(res, SemanticUnderstandingResult)
            self.assertIn("VoiceAnalyzer", res.analyzer_used)
            self.assertIsNotNone(res.voice_analysis)

    def test_pipeline_run_contract(self):
        sample_ctx = self.contexts[0]
        out_dict = self.pipeline.run(sample_ctx)
        self.assertIsInstance(out_dict, dict)
        self.assertIn("message_id", out_dict)
        self.assertIn("scores", out_dict)
        self.assertIn("suggested_message_type", out_dict)


if __name__ == "__main__":
    unittest.main()
