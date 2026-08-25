"""
Factory for creating and resolving LLM Provider instances.
"""

import logging
from typing import Optional
from app.core.config import settings
from app.providers.base import BaseLLMProvider
from app.providers.nvidia import NvidiaNemotronProvider
from app.providers.local import LocalProvider
from app.providers.openai import OpenAIProvider
from app.providers.lyzr import LyzrProvider

logger = logging.getLogger(__name__)


def get_llm_provider(provider_name: Optional[str] = None) -> BaseLLMProvider:
    """
    Factory function to retrieve the configured LLM provider.
    Defaults to NVIDIA Nemotron, with fallback to Local in DEMO_MODE or when keys are missing.
    """
    name = (provider_name or settings.LLM_PROVIDER).lower()

    if name == "nvidia":
        if not settings.NVIDIA_API_KEY:
            logger.warning("NVIDIA_API_KEY not found in environment. Falling back to LocalProvider for zero-friction demo.")
            return LocalProvider()
        return NvidiaNemotronProvider()

    elif name == "local":
        return LocalProvider()

    elif name == "openai":
        if not settings.OPENAI_API_KEY:
            logger.warning("OPENAI_API_KEY not found. Falling back to LocalProvider.")
            return LocalProvider()
        return OpenAIProvider()

    elif name == "lyzr":
        if not settings.LYZR_API_KEY:
            logger.warning("LYZR_API_KEY not found. Falling back to LocalProvider.")
            return LocalProvider()
        return LyzrProvider()

    else:
        logger.warning(f"Unknown LLM provider '{name}'. Defaulting to LocalProvider.")
        return LocalProvider()
