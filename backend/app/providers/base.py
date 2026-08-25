"""
Base interface for all LLM providers in SentinelX.
Ensures vendor isolation so business logic never couples to a single LLM vendor.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Type, TypeVar
from pydantic import BaseModel, Field

T = TypeVar("T", bound=BaseModel)


class LLMResponse(BaseModel):
    """Standardized response from an LLM call."""
    content: str
    raw_response: Optional[Dict[str, Any]] = None
    provider_name: str
    model_name: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    duration_ms: int = 0


class HealthStatus(BaseModel):
    """Health check outcome for an LLM provider."""
    is_available: bool
    provider_name: str
    model_name: str
    latency_ms: int = 0
    message: str = "Healthy"
    error: Optional[str] = None


class BaseLLMProvider(ABC):
    """
    Abstract Base Class for LLM providers.
    All agents interact exclusively with this interface.
    """

    def __init__(self, provider_name: str, default_model: str):
        self.provider_name = provider_name
        self.default_model = default_model

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2048,
        **kwargs
    ) -> LLMResponse:
        """Generate unstructured text completion."""
        pass

    @abstractmethod
    async def generate_structured(
        self,
        prompt: str,
        schema: Type[T],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs
    ) -> T:
        """
        Generate structured output validated against a Pydantic schema.
        Must enforce schema adherence or safely parse and retry.
        """
        pass

    @abstractmethod
    async def health_check(self) -> HealthStatus:
        """Perform a liveness and authentication check against the LLM API."""
        pass
