"""
Remediation Action Schemas, Impact Prediction Models, and Rollback Runbooks.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RemediationAction(BaseModel):
    """Specific vendor CLI fix and rollback script for a single non-compliant control."""
    action_id: str
    finding_id: str
    rule_id: str
    title: str
    vendor: str
    cli_command_snippet: str = Field(description="Exact vendor CLI commands to remediate the vulnerability")
    rollback_snippet: str = Field(description="Exact undo commands to revert state")
    explanation: str = Field(description="Why this remediation secures the parameter")
    blast_radius: str = Field(default="LOCAL_MANAGEMENT", description="'NONE' | 'LOCAL_MANAGEMENT' | 'INTERFACE_RESTART' | 'DEVICE_REBOOT'")
    disconnects_active_sessions: bool = Field(default=False, description="Whether applying this could terminate active admin sessions")
    causes_traffic_drop: bool = Field(default=False, description="Whether transit user traffic may be interrupted")
    affects_routing_protocols: bool = Field(default=False)
    requires_reboot: bool = Field(default=False)
    requires_human_approval: bool = Field(default=True, description="Strict safety gate requiring administrator confirmation")
    is_approved: bool = Field(default=False)
    prerequisites: List[str] = Field(default_factory=list)
    validation_command: str = Field(description="Verification command to run after applying fix")


class RemediationPlan(BaseModel):
    """Comprehensive remediation runbook across all audited findings."""
    audit_id: str
    vendor: str
    total_actions: int
    actions: List[RemediationAction] = Field(default_factory=list)
    combined_script: str
    combined_rollback_script: str
    requires_maintenance_window: bool
    predicted_impact_summary: str


class RemediationInput(BaseModel):
    """Input payload for RemediationAgent."""
    audit_id: str
    vendor: str = "Cisco"
    findings: List[Dict[str, Any]]


class RemediationOutput(BaseModel):
    """Structured output returned by RemediationAgent."""
    audit_id: str
    vendor: str
    remediation_plan: RemediationPlan
    total_actions_count: int
    requires_maintenance_window: bool
    pending_approvals_count: int
