"""
Adaptive Learning & Human Training Loop API Endpoints.
Implements the core 'Teach Once. Audit Forever.' capability.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.agents.training import training_agent, TrainingAgent
from app.schemas.training import (
    TrainingProposal,
    HumanFeedbackPayload,
    LearnedMappingRecord,
    ReAuditRequest,
)
from app.services.compliance_service import compliance_service

router = APIRouter()


@router.get("/proposals", response_model=List[TrainingProposal])
async def list_pending_proposals():
    """List pending AI-suggested semantic syntax mapping proposals."""
    proposals = training_agent.list_pending_proposals()
    if not proposals:
        # Pre-seed with default Vendor-X benchmark proposal if list is empty
        p = training_agent.propose_unknown_pattern(
            raw_pattern="set xyz-timeout 900",
            vendor="Vendor-X",
            example_snippet="set xyz-timeout 900"
        )
        return [p]
    return proposals


@router.post("/propose", response_model=TrainingProposal)
async def generate_syntax_proposal(
    raw_pattern: str,
    vendor: str = "Vendor-X"
):
    """Formulate an AI semantic hypothesis for an unmapped configuration command."""
    return training_agent.propose_unknown_pattern(raw_pattern=raw_pattern, vendor=vendor)


@router.post("/confirm", response_model=LearnedMappingRecord)
async def confirm_syntax_mapping(
    feedback: HumanFeedbackPayload,
    db: AsyncSession = Depends(get_db)
):
    """
    SecOps Administrator confirmation gate.
    Compiles confirmed mapping into deterministic regex and persists in memory and audit trail.
    """
    record = training_agent.confirm_proposal(feedback)
    return record


@router.get("/mappings", response_model=List[LearnedMappingRecord])
async def list_learned_mappings(vendor: Optional[str] = None):
    """List all permanently learned vendor syntax rules in SentinelX memory."""
    return training_agent.list_learned_mappings(vendor)


@router.post("/re-audit")
async def execute_re_audit(
    request: ReAuditRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Demonstrates 'Teach Once. Audit Forever.' by re-auditing a configuration
    using previously confirmed learned mappings.
    """
    audit_id = request.audit_id or f"re-audit-{request.vendor.lower()}"
    result = await compliance_service.audit_configuration(
        content=request.content,
        filename=request.filename,
        framework=request.framework,
        audit_id=audit_id,
        db=db
    )
    return {
        "status": "SUCCESS",
        "message": f"Successfully re-audited {request.vendor} configuration using learned syntax memory.",
        "learned_rules_active": len(training_agent.list_learned_mappings(request.vendor)),
        "audit_result": result,
    }
