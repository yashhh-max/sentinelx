"""
Adaptive Learning Schemas and Human-in-the-Loop Training Contracts.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class TrainingProposal(BaseModel):
    """AI-proposed semantic mapping for an unmapped configuration directive."""
    proposal_id: str
    vendor: str
    raw_pattern: str = Field(description="Unseen configuration command, e.g. 'set xyz-timeout 900'")
    candidate_field: str = Field(description="Target normalized schema field, e.g. 'management.session_timeout_seconds'")
    candidate_value: Any = Field(description="Extracted value, e.g. 900")
    candidate_value_type: str = Field(default="integer", description="'integer' | 'boolean' | 'string' | 'list'")
    confidence: float = Field(ge=0.0, le=1.0, description="Semantic confidence score from reasoning engine")
    explanation: str = Field(description="Explanation of why this syntax maps to the target field")
    status: str = Field(default="PENDING_REVIEW", description="'PENDING_REVIEW' | 'CONFIRMED' | 'REJECTED'")
    proposed_regex: str = Field(description="Compiled deterministic regex pattern")
    example_snippet: str


class HumanFeedbackPayload(BaseModel):
    """SecOps administrator verification payload confirming or overriding a candidate mapping."""
    proposal_id: str
    vendor: str
    raw_pattern: str
    confirmed_field: str = Field(description="Final authorized normalized field")
    reviewer_name: str = Field(default="SecOps Administrator", description="Author of the rule")
    notes: Optional[str] = Field(default=None, description="Rationale for approving this mapping")


class LearnedMappingRecord(BaseModel):
    """Persistent learned syntax mapping active in SentinelX memory."""
    mapping_id: str
    vendor: str
    pattern_signature: str
    target_field: str
    compiled_regex: str
    transformation_rule: str
    confidence: float = Field(default=1.0, description="Deterministic confidence once confirmed by human")
    status: str = Field(default="ACTIVE")
    created_by: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    verification_notes: Optional[str] = None


class ReAuditRequest(BaseModel):
    """Request to re-audit a configuration using newly learned syntax rules."""
    vendor: str = "Vendor-X"
    content: str
    filename: str = "synthetic_vendor_x_switch.cfg"
    framework: str = "CIS"
    audit_id: Optional[str] = None
