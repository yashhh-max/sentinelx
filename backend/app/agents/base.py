"""
Base Agent Abstract Class and Contract Definition for SentinelX.
Enforces the SentinelX Agent Contract, telemetry, evidence logging, and error handling.
"""

from abc import ABC, abstractmethod
import time
import logging
from typing import Any, Dict, List, Optional, Type
from datetime import datetime, timezone
from pydantic import BaseModel, ValidationError

from app.schemas.agent import AgentResult, AgentMetadata, ToolCallRecord
from app.providers.base import BaseLLMProvider
from app.providers.factory import get_llm_provider
from app.core.events import event_bus

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """
    Abstract Base Agent for all SentinelX autonomous agents.
    Every agent in the audit graph inherits from this class.
    """

    name: str = "BaseAgent"
    version: str = "1.0.0"
    role: str = "Core Audit Component"
    description: str = "Base agent specification"
    input_schema: Type[BaseModel]
    output_schema: Type[BaseModel]

    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        self.provider = provider or get_llm_provider()
        self.tool_calls: List[ToolCallRecord] = []
        self.evidence_refs: List[str] = []

    def record_tool_call(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
        result_summary: str,
        duration_ms: int = 0
    ) -> None:
        """Log a deterministic tool execution."""
        record = ToolCallRecord(
            tool_name=tool_name,
            arguments=arguments,
            result_summary=result_summary,
            duration_ms=duration_ms,
            timestamp=datetime.now(timezone.utc).isoformat()
        )
        self.tool_calls.append(record)

    def add_evidence(self, evidence_ref: str) -> None:
        """Attach an evidence identifier to this agent run."""
        if evidence_ref not in self.evidence_refs:
            self.evidence_refs.append(evidence_ref)

    def get_metadata(self) -> AgentMetadata:
        """Return agent metadata declaration."""
        return AgentMetadata(
            name=self.name,
            version=self.version,
            role=self.role,
            description=self.description,
            input_schema_name=self.input_schema.__name__,
            output_schema_name=self.output_schema.__name__,
            required_provider=self.provider.provider_name,
            is_active=True
        )

    @abstractmethod
    async def run(self, input_data: BaseModel, audit_id: Optional[str] = None) -> AgentResult:
        """
        Core agent execution logic. Subclasses implement their domain workflow here.
        """
        pass

    async def execute(self, raw_input: Dict[str, Any], audit_id: Optional[str] = None) -> AgentResult:
        """
        Standard execution harness with input validation, telemetry, event publishing, and error capture.
        """
        start_time = time.time()
        self.tool_calls = []
        self.evidence_refs = []

        # Validate input schema
        try:
            validated_input = self.input_schema.model_validate(raw_input)
        except ValidationError as err:
            duration_ms = int((time.time() - start_time) * 1000)
            return AgentResult(
                agent_name=self.name,
                status="failed",
                confidence=0.0,
                decision_summary=f"Input validation error: {str(err)}",
                data={},
                evidence_refs=[],
                tool_calls=[],
                duration_ms=duration_ms,
                provider=self.provider.provider_name,
                model=self.provider.default_model,
                errors=[str(err)]
            )

        # Notify workflow event bus of stage start
        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": self.name.lower().replace("agent", ""),
                "agent_name": self.name,
                "event_type": "STAGE_STARTED",
                "status": "running",
                "message": f"{self.name} started execution.",
            })

        try:
            result = await self.run(validated_input, audit_id=audit_id)
            result.duration_ms = int((time.time() - start_time) * 1000)
            for tool in self.tool_calls:
                if tool not in result.tool_calls:
                    result.tool_calls.append(tool)
            for ref in self.evidence_refs:
                if ref not in result.evidence_refs:
                    result.evidence_refs.append(ref)
            result.provider = self.provider.provider_name
            result.model = self.provider.default_model

            # Validate output data schema if provided
            if result.data and self.output_schema:
                try:
                    self.output_schema.model_validate(result.data)
                except ValidationError as val_err:
                    logger.warning(f"Agent {self.name} output validation warning: {val_err}")

            if audit_id:
                await event_bus.publish({
                    "audit_id": audit_id,
                    "node_id": self.name.lower().replace("agent", ""),
                    "agent_name": self.name,
                    "event_type": "STAGE_COMPLETED",
                    "status": result.status,
                    "message": result.decision_summary,
                    "payload": {
                        "confidence": result.confidence,
                        "duration_ms": result.duration_ms,
                        "evidence_refs": result.evidence_refs
                    }
                })

            return result

        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            logger.exception(f"Unhandled error in agent {self.name}: {str(e)}")

            if audit_id:
                await event_bus.publish({
                    "audit_id": audit_id,
                    "node_id": self.name.lower().replace("agent", ""),
                    "agent_name": self.name,
                    "event_type": "STAGE_FAILED",
                    "status": "failed",
                    "message": f"Execution failed: {str(e)}",
                })

            return AgentResult(
                agent_name=self.name,
                status="failed",
                confidence=0.0,
                decision_summary=f"Agent execution encountered exception: {str(e)}",
                data={},
                evidence_refs=self.evidence_refs,
                tool_calls=self.tool_calls,
                duration_ms=duration_ms,
                provider=self.provider.provider_name,
                model=self.provider.default_model,
                errors=[str(e)]
            )

    async def health_check(self) -> Dict[str, Any]:
        """Perform agent health and dependency check."""
        provider_health = await self.provider.health_check()
        return {
            "agent_name": self.name,
            "status": "healthy" if provider_health.is_available else "degraded",
            "provider_health": provider_health.model_dump()
        }
