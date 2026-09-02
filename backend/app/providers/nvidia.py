"""
NVIDIA Nemotron 3 Ultra Provider Integration.
Uses OpenAI-compatible client targeting https://integrate.api.nvidia.com/v1
Model: nvidia/nemotron-3-ultra-550b-a55b
"""

import time
import json
import logging
from typing import Any, Dict, Optional, Type, TypeVar
from pydantic import BaseModel, ValidationError
from openai import AsyncOpenAI

from app.core.config import settings
from app.core.security import sanitize_config
from app.providers.base import BaseLLMProvider, LLMResponse, HealthStatus

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class NvidiaNemotronProvider(BaseLLMProvider):
    """
    NVIDIA Nemotron Provider.
    Primary reasoning engine for semantic configuration parsing, unknown syntax interpretation,
    adversarial verification, and remediation reasoning.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key if api_key is not None else settings.NVIDIA_API_KEY
        self.base_url = base_url or settings.NVIDIA_BASE_URL
        self.model = model or settings.NVIDIA_MODEL
        super().__init__(provider_name="nvidia", default_model=self.model)

        if self.api_key:
            self.client = AsyncOpenAI(
                api_key=self.api_key,
                base_url=self.base_url,
                timeout=10.0,
                max_retries=1,
            )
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
        """Call NVIDIA Nemotron API with credential sanitization."""
        if not self.client:
            raise ValueError("NVIDIA_API_KEY is not configured on the backend.")

        # Sanitize prompt to ensure zero sensitive credentials reach NVIDIA API
        sanitized_prompt, redactions = sanitize_config(prompt)
        if redactions > 0:
            logger.info(f"Sanitized {redactions} credentials from prompt before NVIDIA API call.")

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": sanitized_prompt})

        start_time = time.time()
        try:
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
        except Exception as e:
            logger.error(f"NVIDIA Nemotron API invocation error: {str(e)}")
            raise

    async def generate_structured(
        self,
        prompt: str,
        schema: Type[T],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs
    ) -> T:
        """
        Generate structured output adhering to schema.
        Appends JSON schema instructions and validates output with Pydantic.
        """
        json_instruction = (
            f"\n\nYou MUST return ONLY valid JSON matching this schema:\n"
            f"{json.dumps(schema.model_json_schema(), indent=2)}\n"
            f"Do not include markdown code blocks, backticks, or explanatory text. Return raw JSON only."
        )

        full_prompt = f"{prompt}\n{json_instruction}"
        sys_prompt = system_prompt or "You are an enterprise network security compliance reasoning engine."

        response = await self.generate(
            prompt=full_prompt,
            system_prompt=sys_prompt,
            temperature=temperature,
            **kwargs
        )

        raw_text = response.content.strip()
        # Clean potential markdown wrapping if returned
        if raw_text.startswith("```json"):
            raw_text = raw_text[7:]
        if raw_text.startswith("```"):
            raw_text = raw_text[3:]
        if raw_text.endswith("```"):
            raw_text = raw_text[:-3]
        raw_text = raw_text.strip()

        try:
            parsed_json = json.loads(raw_text)
            return schema.model_validate(parsed_json)
        except (json.JSONDecodeError, ValidationError) as err:
            logger.warning(f"Initial JSON validation failed: {str(err)}. Retrying with corrective prompt...")
            # Retry once with strict correction prompt
            corrective_prompt = (
                f"The previous output failed JSON schema validation with error: {str(err)}.\n"
                f"Original output was:\n{raw_text}\n"
                f"Please fix and output ONLY the valid JSON object strictly matching:\n"
                f"{json.dumps(schema.model_json_schema())}"
            )
            retry_res = await self.generate(
                prompt=corrective_prompt,
                system_prompt="You are a strict JSON formatter.",
                temperature=0.0
            )
            retry_text = retry_res.content.strip()
            if retry_text.startswith("```json"):
                retry_text = retry_text[7:]
            if retry_text.startswith("```"):
                retry_text = retry_text[3:]
            if retry_text.endswith("```"):
                retry_text = retry_text[:-3]
            retry_text = retry_text.strip()
            parsed_retry = json.loads(retry_text)
            return schema.model_validate(parsed_retry)

    async def health_check(self) -> HealthStatus:
        """Check NVIDIA Nemotron API connectivity."""
        if not self.client:
            return HealthStatus(
                is_available=False,
                provider_name=self.provider_name,
                model_name=self.model,
                message="NVIDIA_API_KEY not configured",
                error="Missing API Key"
            )

        start_time = time.time()
        try:
            # Send a minimal test prompt with short timeout
            res = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=5,
                timeout=2.0
            )
            latency_ms = int((time.time() - start_time) * 1000)
            return HealthStatus(
                is_available=True,
                provider_name=self.provider_name,
                model_name=self.model,
                latency_ms=latency_ms,
                message="NVIDIA Nemotron 3 Ultra operational"
            )
        except Exception as e:
            latency_ms = int((time.time() - start_time) * 1000)
            return HealthStatus(
                is_available=False,
                provider_name=self.provider_name,
                model_name=self.model,
                latency_ms=latency_ms,
                message="API call failed",
                error=str(e)
            )
