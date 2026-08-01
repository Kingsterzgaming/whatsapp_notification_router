"""Unit tests for Step 1: Dataset Loading, Validation, Caching & Context Preparation."""

import unittest
from pathlib import Path

from src.config.settings import get_settings
from src.validators.dataset_validator import DatasetValidator
from src.validators.relationship_validator import RelationshipValidator
from src.cache.dataset_cache import DatasetCache
from src.utils.media_resolver import MediaResolver
from src.context.context_builder import ContextBuilder


class TestStep1IngestionAndContext(unittest.TestCase):
    """Test suite for Step 1 data ingestion and context building pipeline."""

    @classmethod
    def setUpClass(cls):
        cls.settings = get_settings()
        cls.dataset_dir = cls.settings.dataset_dir

    def test_01_schema_validation(self):
        """Test dataset schema validation across all 12 CSV files."""
        validator = DatasetValidator(self.dataset_dir)
        report = validator.validate_all()
        self.assertTrue(report["all_valid"], f"Schema validation failed: {report['details']}")
        self.assertGreaterEqual(report["passed_count"], 12)

    def test_02_dataset_caching(self):
        """Test dataset loading and caching in memory."""
        cache = DatasetCache(self.dataset_dir)
        cache.load_all()

        self.assertGreater(len(cache.users), 0)
        self.assertGreater(len(cache.groups), 0)
        self.assertGreater(len(cache.businesses), 0)
        self.assertGreater(len(cache.messages), 0)

    def test_03_relationship_validation(self):
        """Test relationship validation between entities."""
        cache = DatasetCache(self.dataset_dir)
        cache.load_all()

        rel_validator = RelationshipValidator(cache)
        report = rel_validator.validate_relationships()
        self.assertTrue(report["valid"], f"Relationship errors: {report['errors']}")

    def test_04_media_resolution(self):
        """Test media path resolution and audit."""
        cache = DatasetCache(self.dataset_dir)
        cache.load_all()

        resolver = MediaResolver(self.dataset_dir)
        audit = resolver.audit_all_media(
            images=list(cache.images.values()),
            voice_notes=list(cache.voice_notes.values()),
        )
        self.assertIn("total_media_registered", audit)
        self.assertGreater(audit["total_media_registered"], 0)

    def test_05_context_building(self):
        """Test building unified MessageContext objects."""
        cache = DatasetCache(self.dataset_dir)
        cache.load_all()

        builder = ContextBuilder(cache)
        contexts = builder.build_all_contexts()

        self.assertGreater(len(contexts), 0)
        sample_ctx = contexts[0]

        ctx_dict = sample_ctx.to_dict()
        self.assertIn("message", ctx_dict)
        self.assertIn("message_id", ctx_dict["message"])

        summary_text = sample_ctx.format_summary_text()
        self.assertTrue(summary_text.startswith("=== MESSAGE CONTEXT"))


if __name__ == "__main__":
    unittest.main()
