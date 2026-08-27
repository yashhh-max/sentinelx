"""Test structured output validation and schema enforcement for NVIDIA Nemotron provider."""

import pytest
from pydantic import BaseModel, Field
from app.providers.nvidia import NvidiaNemotronProvider
from app.providers.local import LocalProvider


class MockHypothesisSchema(BaseModel):
    is_false_positive: bool
    confidence: float = Field(ge=0.0, le=1.0)
    challenge_reason: str


@pytest.mark.asyncio
async def test_local_provider_structured_output():
    provider = LocalProvider()
    result = await provider.generate_structured("Evaluate false positive", MockHypothesisSchema)
    assert isinstance(result, MockHypothesisSchema)
    assert result.confidence == 0.95


@pytest.mark.asyncio
async def test_nvidia_provider_initialization_and_health():
    # When empty API key is provided, health_check returns clean non-crashing degraded status
    provider = NvidiaNemotronProvider(api_key="")
    health = await provider.health_check()
    assert health.provider_name == "nvidia"
    assert health.model_name == "nvidia/nemotron-3-ultra-550b-a55b"
    assert health.is_available is False
