"""
Lyzr Provider Integration (Optional Provider).
Ensures non-blocking architecture if Lyzr credits are unavailable.
"""

from typing import Any, Dict, Optional, Type, TypeVar
from pydantic import BaseModel
from app.core.config import settings
from app.providers.base import BaseLLMProvider, LLMResponse, HealthStatus

T = TypeVar("T", bound=BaseModel)


class LyzrProvider(BaseLLMProvider):
    """
    Lyzr Agent Provider (Optional).
    Gracefully degrades if no API key is provided.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or settings.LYZR_API_KEY
        super().__init__(provider_name="lyzr", default_model="lyzr-agent-api")

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2048,
        **kwargs
    ) -> LLMResponse:
        if not self.api_key:
            raise ValueError("LYZR_API_KEY is not configured.")
        # Lyzr API call stub
        return LLMResponse(
            content="Lyzr agent invocation response",
            provider_name=self.provider_name,
            model_name=self.default_model
        )

    async def generate_structured(
        self,
        prompt: str,
        schema: Type[T],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs
    ) -> T:
        raise NotImplementedError("Structured output via Lyzr is optional in this release.")

    async def health_check(self) -> HealthStatus:
        if not self.api_key:
            return HealthStatus(
                is_available=False,
                provider_name=self.provider_name,
                model_name=self.default_model,
                message="Lyzr key not configured (optional provider)"
            )
        return HealthStatus(
            is_available=True,
            provider_name=self.provider_name,
            model_name=self.default_model,
            message="Lyzr provider configured"
        )
