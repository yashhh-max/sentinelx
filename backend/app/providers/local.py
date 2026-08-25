"""
Local Deterministic / Heuristic Provider.
Enables full offline demo execution and unit testing without cloud API keys.
"""

import time
import json
import logging
from typing import Any, Dict, Optional, Type, TypeVar
from pydantic import BaseModel

from app.providers.base import BaseLLMProvider, LLMResponse, HealthStatus

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class LocalProvider(BaseLLMProvider):
    """
    Local Provider for offline DEMO_MODE and zero-network testing.
    Uses deterministic heuristic engines to supply agent reasoning.
    """

    def __init__(self, model: str = "local-heuristic-v1"):
        super().__init__(provider_name="local", default_model=model)

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2048,
        **kwargs
    ) -> LLMResponse:
        """Deterministic local response generator."""
        start_time = time.time()
        time.sleep(0.05)  # Simulate minor processing delay
        
        content = (
            "Local deterministic heuristic execution completed. "
            "Analyzed security posture and verified rule constraints against normalized network state."
        )

        return LLMResponse(
            content=content,
            provider_name=self.provider_name,
            model_name=self.default_model,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(content.split()),
            duration_ms=int((time.time() - start_time) * 1000),
        )

    async def generate_structured(
        self,
        prompt: str,
        schema: Type[T],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        **kwargs
    ) -> T:
        """
        Generate structured output using schema defaults or mock values.
        """
        # Create an instance with dummy or schema defaults
        schema_json = schema.model_json_schema()
        properties = schema_json.get("properties", {})
        
        mock_data: Dict[str, Any] = {}
        for prop_name, prop_spec in properties.items():
            prop_type = prop_spec.get("type", "string")
            if prop_type == "string":
                mock_data[prop_name] = f"local_deterministic_{prop_name}"
            elif prop_type == "integer":
                mock_data[prop_name] = 1
            elif prop_type == "number":
                mock_data[prop_name] = 0.95
            elif prop_type == "boolean":
                mock_data[prop_name] = True
            elif prop_type == "array":
                mock_data[prop_name] = []
            elif prop_type == "object":
                mock_data[prop_name] = {}
        
        try:
            return schema.model_validate(mock_data)
        except Exception:
            # Fallback to empty instantiation
            return schema.model_construct(**mock_data)

    async def health_check(self) -> HealthStatus:
        """Local provider is always operational."""
        return HealthStatus(
            is_available=True,
            provider_name=self.provider_name,
            model_name=self.default_model,
            latency_ms=1,
            message="Local Heuristic Provider is operational (DEMO_MODE ready)"
        )
