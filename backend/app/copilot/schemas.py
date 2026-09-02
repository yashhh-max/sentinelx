"""
Pydantic Schemas for SentinelX Copilot: Intents, Tool Contracts, Citations, and Chat Payloads.
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CopilotIntent(str, Enum):
    READ_AUDIT = "READ_AUDIT"
    READ_FINDINGS = "READ_FINDINGS"
    READ_DEVICE = "READ_DEVICE"
    READ_COMPLIANCE = "READ_COMPLIANCE"
    READ_RISK = "READ_RISK"
    READ_EVIDENCE = "READ_EVIDENCE"
    READ_WORKFLOW = "READ_WORKFLOW"
    READ_LEARNING = "READ_LEARNING"
    READ_REMEDIATION = "READ_REMEDIATION"
    VERIFY_INTEGRITY = "VERIFY_INTEGRITY"
    GENERATE_REPORT = "GENERATE_REPORT"
    SIMULATE_REMEDIATION = "SIMULATE_REMEDIATION"
    REQUEST_APPROVAL = "REQUEST_APPROVAL"
    OTHER = "OTHER"


class CopilotExecutionMode(str, Enum):
    FAST_FACTUAL = "FAST_FACTUAL"
    REASONING = "REASONING"


class CopilotConfidence(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INSUFFICIENT_EVIDENCE = "INSUFFICIENT_EVIDENCE"


class EvidenceCitation(BaseModel):
    source_file: Optional[str] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    evidence_ref: Optional[str] = None
    audit_id: Optional[str] = None
    finding_id: Optional[str] = None
    snippet: Optional[str] = None
    citation_text: str


class CopilotAction(BaseModel):
    action_type: str  # VIEW_EVIDENCE, VIEW_FINDING, VIEW_REMEDIATION, REQUEST_APPROVAL, DOWNLOAD_REPORT
    label: str
    target_id: Optional[str] = None
    payload: Optional[Dict[str, Any]] = None


class ToolActivityRecord(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    status: str = "SUCCESS"  # SUCCESS, FAILED, DENIED
    summary: str
    duration_ms: int = 0


class FindingSummary(BaseModel):
    """Precomputed, authoritative finding summary extracted from ground truth."""
    finding_id: str
    device: str
    control_id: str
    status: str
    expected: str
    actual: str
    evidence_id: Optional[str] = None
    evidence_ref: Optional[str] = None
    verification_status: str
    risk: str


class CopilotTelemetry(BaseModel):
    """Internal latency and execution diagnostics."""
    intent_classification_ms: int = 0
    retrieval_ms: int = 0
    llm_ms: int = 0
    guard_ms: int = 0
    total_latency_ms: int = 0
    cache_hit: bool = False
    tool_count: int = 0
    execution_mode: str = "FAST_FACTUAL"
    guard_verified: bool = True
    guard_retries: int = 0


class ScopedContext(BaseModel):
    audit_id: Optional[str] = None
    finding_id: Optional[str] = None
    device_id: Optional[str] = None
    vendor: Optional[str] = None


class CopilotChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: Optional[str] = None
    user_id: str = "secops-admin"
    user_role: str = "SECURITY_ADMIN"  # SOC_ANALYST, SECURITY_ADMIN, CISO, APPROVER, AUDITOR
    context: Optional[ScopedContext] = None


class CopilotChatResponse(BaseModel):
    answer: str
    confidence: CopilotConfidence
    intent: CopilotIntent
    execution_mode: CopilotExecutionMode = CopilotExecutionMode.FAST_FACTUAL
    finding_summary: Optional[FindingSummary] = None
    citations: List[EvidenceCitation] = []
    tools_used: List[ToolActivityRecord] = []
    actions: List[CopilotAction] = []
    session_id: str
    provider_used: str = "nvidia"
    latency_ms: int = 0
    reasoning_summary: Optional[str] = None
    telemetry: Optional[CopilotTelemetry] = None


class CopilotSessionHistoryItem(BaseModel):
    id: str
    role: str
    content: str
    confidence: Optional[str] = None
    intent: Optional[str] = None
    citations: List[Dict[str, Any]] = []
    tools_used: List[Dict[str, Any]] = []
    actions: List[Dict[str, Any]] = []
    created_at: str


class CopilotStatusResponse(BaseModel):
    status: str
    default_provider: str
    nvidia_available: bool
    local_fallback_available: bool
    model_name: str
    max_tool_calls_per_turn: int = 10
    active_tools_count: int = 22
