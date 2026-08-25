"""
Standard Agent Input, Output, and Execution Telemetry Schemas.
Enforces the SentinelX Agent Contract.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class ToolCallRecord(BaseModel):
    """Log of a deterministic tool invocation executed by an agent."""
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    result_summary: str
    duration_ms: int = 0
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AgentResult(BaseModel):
    """
    Standardized result contract returned by every SentinelX agent.
    Never stores private chain-of-thought; stores explainable decision summaries and evidence.
    """
    agent_name: str
    status: str = Field(description="'completed' | 'failed' | 'waiting_approval' | 'skipped'")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    decision_summary: str = Field(description="Concise, explainable justification of agent actions")
    data: Dict[str, Any] = Field(default_factory=dict, description="Structured agent output payload")
    evidence_refs: List[str] = Field(default_factory=list, description="Linked evidence identifiers, e.g. ['EV-101', 'EV-104']")
    tool_calls: List[ToolCallRecord] = Field(default_factory=list, description="Deterministic tools invoked")
    duration_ms: int = Field(default=0, ge=0)
    provider: str = Field(default="local")
    model: Optional[str] = None
    errors: Optional[List[str]] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AgentMetadata(BaseModel):
    """Metadata describing an agent's identity, capabilities, and dependencies."""
    name: str
    version: str
    role: str
    description: str
    input_schema_name: str
    output_schema_name: str
    required_provider: str = "any"  # 'nvidia', 'local', 'any'
    is_active: bool = True
