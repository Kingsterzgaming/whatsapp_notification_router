"""AI Provider Factory for dynamic instantiation based on configuration."""

import os
from typing import Optional

from src.ai.providers.base_provider import BaseAIProvider
from src.ai.providers.heuristic_provider import HeuristicAIProvider
from src.ai.providers.gemini_provider import GeminiAIProvider
from src.config.settings import get_settings
from src.utils.logger import get_logger

logger = get_logger("AIProviderFactory")


def get_ai_provider(provider_name: Optional[str] = None) -> BaseAIProvider:
    """Factory function returning configured BaseAIProvider instance."""
    if not provider_name:
        settings = get_settings()
        provider_name = os.getenv("AI_PROVIDER", getattr(settings, "ai_provider", "heuristic"))

    name = provider_name.lower().strip()

    if name in ("gemini", "google"):
        api_key = os.getenv("GEMINI_API_KEY")
        if api_key:
            logger.info("Initializing GeminiAIProvider with API Key.")
            return GeminiAIProvider(api_key=api_key)
        else:
            logger.info("GEMINI_API_KEY missing. Defaulting to HeuristicAIProvider.")
            return HeuristicAIProvider()
    elif name in ("heuristic", "rule_based", "local"):
        logger.info("Initializing HeuristicAIProvider.")
        return HeuristicAIProvider()
    else:
        logger.warning(f"Unknown AI provider name '{provider_name}'. Defaulting to HeuristicAIProvider.")
        return HeuristicAIProvider()
