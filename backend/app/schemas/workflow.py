"""
Schemas for Workflow Events, Node States, and Visual Graph Orchestration.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class WorkflowEvent(BaseModel):
    """Event emitted during an agent workflow execution."""
    audit_id: str
    node_id: str
    agent_name: str
    event_type: str = Field(description="'STAGE_STARTED' | 'STAGE_PROGRESS' | 'STAGE_COMPLETED' | 'STAGE_FAILED' | 'WAITING_APPROVAL'")
    status: str = Field(description="'pending' | 'running' | 'completed' | 'failed' | 'waiting_approval'")
    message: str
    payload: Optional[Dict[str, Any]] = None
    evidence_ref: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class WorkflowNodeData(BaseModel):
    """Node data format for @xyflow/react frontend consumption."""
    id: str
    label: str
    agent_name: str
    stage_number: int
    status: str = Field(default="pending")  # pending, running, completed, failed, waiting_approval
    duration_ms: int = 0
    confidence: float = 1.0
    summary: str = ""
    evidence_refs: List[str] = Field(default_factory=list)
    provider: str = "nvidia"
    model: Optional[str] = None
    category: Optional[str] = "analysis"  # input, analysis, security, learning, output
    inputs: Optional[Dict[str, Any]] = None
    outputs: Optional[Dict[str, Any]] = None
    tool_calls: List[Dict[str, Any]] = Field(default_factory=list)
    errors: Optional[List[str]] = None


class WorkflowNode(BaseModel):
    """React Flow compatible node object."""
    id: str
    type: str = "agentNode"
    position: Dict[str, float]  # {'x': float, 'y': float}
    data: WorkflowNodeData


class WorkflowEdge(BaseModel):
    """React Flow compatible edge object."""
    id: str
    source: str
    target: str
    animated: bool = False
    style: Optional[Dict[str, Any]] = None


class WorkflowGraphResponse(BaseModel):
    """Complete graph definition for an audit."""
    audit_id: str
    status: str
    nodes: List[WorkflowNode]
    edges: List[WorkflowEdge]
    total_duration_ms: int = 0
    compliance_score: Optional[float] = None
