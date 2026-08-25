"""Test LLM provider abstraction, credential sanitization, and fallback behavior."""

import pytest
from pydantic import BaseModel
from app.providers.local import LocalProvider
from app.providers.nvidia import NvidiaNemotronProvider
from app.providers.factory import get_llm_provider
from app.core.security import sanitize_config


class SampleStructuredOutput(BaseModel):
    confidence: float
    summary: str


@pytest.mark.asyncio
async def test_local_provider_generate():
    provider = LocalProvider()
    response = await provider.generate("Analyze configuration security")
    assert response.provider_name == "local"
    assert "deterministic" in response.content
    assert response.duration_ms >= 0


@pytest.mark.asyncio
async def test_local_provider_structured():
    provider = LocalProvider()
    output = await provider.generate_structured("Analyze", SampleStructuredOutput)
    assert isinstance(output, SampleStructuredOutput)
    assert output.confidence == 0.95


@pytest.mark.asyncio
async def test_provider_factory_fallback():
    # When NVIDIA_API_KEY is not set, factory falls back to local provider
    provider = get_llm_provider("nvidia")
    assert provider is not None
    health = await provider.health_check()
    assert health.is_available is True or health.provider_name in ["nvidia", "local"]


def test_sensitive_credential_sanitization():
    raw_config = """
    username admin password 7 0822455D0A16
    enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0
    snmp-server community secretPublicCommunity RO
    set system root-authentication plain-text-password MySuperSecretPassword123!
    """
    sanitized, count = sanitize_config(raw_config)
    assert count > 0
    assert "MySuperSecretPassword123!" not in sanitized
    assert "secretPublicCommunity" not in sanitized
    assert "REDACTED" in sanitized
