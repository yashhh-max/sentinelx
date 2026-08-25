"""
Audit Orchestration API Endpoints.
"""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.agents.orchestrator import OrchestratorAgent
from app.schemas.orchestrator import OrchestratorInput, OrchestratorOutput, AuditPlan

router = APIRouter()
_ORCHESTRATOR_RUNS_CACHE: Dict[str, Dict[str, Any]] = {}


@router.post("/audit", response_model=OrchestratorOutput)
async def run_orchestrated_audit(
    request: OrchestratorInput,
    db: AsyncSession = Depends(get_db)
):
    """
    Trigger end-to-end multi-agent audit orchestrated by OrchestratorAgent.
    """
    orchestrator = OrchestratorAgent()
    result = await orchestrator.execute(request.model_dump(), audit_id=request.audit_id)

    if result.status == "failed":
        raise HTTPException(
            status_code=500,
            detail=f"Orchestration failed: {result.decision_summary}"
        )

    output_data = result.data
    audit_id = output_data.get("audit_id", "audit-default")
    _ORCHESTRATOR_RUNS_CACHE[audit_id] = output_data

    return OrchestratorOutput(**output_data)


@router.get("/audit/{audit_id}/plan", response_model=AuditPlan)
async def get_audit_execution_plan(audit_id: str):
    """Retrieve the generated execution plan for an audit."""
    if audit_id in _ORCHESTRATOR_RUNS_CACHE:
        plan_dict = _ORCHESTRATOR_RUNS_CACHE[audit_id].get("audit_plan")
        if plan_dict:
            return AuditPlan(**plan_dict)

    raise HTTPException(status_code=404, detail=f"Audit plan for '{audit_id}' not found")
