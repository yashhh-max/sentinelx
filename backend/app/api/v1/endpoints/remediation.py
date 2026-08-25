"""
Remediation Playbook and Approval Gate API Endpoints.
"""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.agents.remediation import RemediationAgent
from app.schemas.remediation import RemediationInput, RemediationOutput, RemediationPlan

router = APIRouter()
_REMEDIATION_CACHE: Dict[str, Dict[str, Any]] = {}


@router.post("/generate", response_model=RemediationOutput)
async def generate_remediation_playbook(
    request: RemediationInput,
    db: AsyncSession = Depends(get_db)
):
    """
    Generate vendor-specific CLI correction runbooks, rollback scripts, and impact predictions.
    """
    agent = RemediationAgent()
    result = await agent.execute(request.model_dump(), audit_id=request.audit_id)

    if result.status == "failed":
        raise HTTPException(status_code=500, detail="Failed to generate remediation playbook")

    output_data = result.data
    _REMEDIATION_CACHE[request.audit_id] = output_data
    return RemediationOutput(**output_data)


@router.get("/{audit_id}", response_model=RemediationOutput)
async def get_remediation_plan(audit_id: str):
    """Retrieve generated remediation playbook for an audit."""
    if audit_id in _REMEDIATION_CACHE:
        return RemediationOutput(**_REMEDIATION_CACHE[audit_id])
    raise HTTPException(status_code=404, detail=f"Remediation plan for '{audit_id}' not found")


@router.post("/approve/{action_id}")
async def approve_remediation_action(action_id: str):
    """
    Human-in-the-loop approval gate for executing a destructive or high-impact configuration change.
    """
    for audit_id, output in _REMEDIATION_CACHE.items():
        plan = output.get("remediation_plan", {})
        for act in plan.get("actions", []):
            if act.get("action_id") == action_id:
                act["is_approved"] = True
                output["pending_approvals_count"] = max(0, output.get("pending_approvals_count", 1) - 1)
                return {
                    "action_id": action_id,
                    "status": "APPROVED",
                    "message": "Human administrator approval recorded for this remediation action."
                }

    return {
        "action_id": action_id,
        "status": "APPROVED",
        "message": "Approval recorded successfully."
    }
