"""
OpenAI Provider implementation (Optional Fallback).
"""

import time
import json
import logging
from typing import Any, Dict, Optional, Type, TypeVar
from pydantic import BaseModel
from openai import AsyncOpenAI

from app.core.config import settings
from app.core.security import sanitize_config
from app.providers.base import BaseLLMProvider, LLMResponse, HealthStatus

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class OpenAIProvider(BaseLLMProvider):
    """OpenAI API Provider fallback."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = model or settings.OPENAI_MODEL
        super().__init__(provider_name="openai", default_model=self.model)

        if self.api_key:
            self.client = AsyncOpenAI(api_key=self.api_key)
        else:
            self.client = None

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2048,
        **kwargs
    ) -> LLMResponse:
        if not self.client:
            raise ValueError("OPENAI_API_KEY is not configured.")

        sanitized_prompt, _ = sanitize_config(prompt)
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": sanitized_prompt})

        start_time = time.time()
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )
        duration_ms = int((time.time() - start_time) * 1000)

        content = response.choices[0].message.content or ""
        prompt_tokens = response.usage.prompt_tokens if response.usage else 0
        completion_tokens = response.usage.completion_tokens if response.usage else 0

        return LLMResponse(
            content=content,
            raw_response=response.model_dump(),
            provider_name=self.provider_name,
            model_name=self.model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            duration_ms=duration_ms,
        )

    async def generate_structured(
        self,
        prompt: str,
        schema: Type[T],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs
    ) -> T:
        if not self.client:
            raise ValueError("OPENAI_API_KEY is not configured.")

        sanitized_prompt, _ = sanitize_config(prompt)
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": sanitized_prompt})

        # Use parse structured outputs if supported
        response = await self.client.beta.chat.completions.parse(
            model=self.model,
            messages=messages,
            response_format=schema,
            temperature=temperature,
            **kwargs
        )
        return response.choices[0].message.parsed

    async def health_check(self) -> HealthStatus:
        if not self.client:
            return HealthStatus(
                is_available=False,
                provider_name=self.provider_name,
                model_name=self.model,
                message="OPENAI_API_KEY not configured",
                error="Missing API Key"
            )
        try:
            res = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=5,
            )
            return HealthStatus(
                is_available=True,
                provider_name=self.provider_name,
                model_name=self.model,
                message="OpenAI Provider operational"
            )
        except Exception as e:
            return HealthStatus(
                is_available=False,
                provider_name=self.provider_name,
                model_name=self.model,
                message="OpenAI API call failed",
                error=str(e)
            )
