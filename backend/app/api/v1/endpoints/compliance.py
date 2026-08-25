"""
Compliance Audit and Policy Rule API Endpoints.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.compliance.models import RuleDefinition, FindingRecord
from app.compliance.rule_loader import rule_loader
from app.services.compliance_service import compliance_service

router = APIRouter()

# In-memory cache for recent compliance audits
_AUDIT_RESULTS_CACHE: Dict[str, Dict[str, Any]] = {}


class ComplianceAuditRequest(BaseModel):
    filename: str = "config.cfg"
    content: str
    framework: str = "ALL"  # "CIS" | "NIST_SP800_53" | "ALL"
    audit_id: Optional[str] = None


class ComplianceAuditResponse(BaseModel):
    audit_id: str
    filename: str
    vendor: str
    platform: str
    framework: str
    line_count: int
    sha256: str
    compliance_score_pct: float
    total_rules_evaluated: int
    passed_rules_count: int
    failed_rules_count: int
    findings_critical: int
    findings_high: int
    findings_medium: int
    findings_low: int
    findings: List[FindingRecord]
    unknown_patterns_count: int


@router.get("/rules", response_model=List[RuleDefinition])
async def list_compliance_rules(framework: str = Query("ALL", description="'CIS' | 'NIST_SP800_53' | 'ALL'")):
    """List all official compliance rules active in the deterministic rule engine."""
    return rule_loader.get_rules_by_framework(framework)


@router.post("/evaluate", response_model=ComplianceAuditResponse)
async def evaluate_compliance(
    request: ComplianceAuditRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Execute end-to-end compliance evaluation on a network configuration:
    Ingestion -> Vendor ID -> AST Parsing -> Normalization -> Rule Evaluation.
    """
    audit_id = request.audit_id or f"audit-{request.filename.split('.')[0]}"
    
    result = await compliance_service.audit_configuration(
        content=request.content,
        filename=request.filename,
        framework=request.framework,
        audit_id=audit_id,
        db=db
    )

    _AUDIT_RESULTS_CACHE[audit_id] = result
    return ComplianceAuditResponse(**result)


@router.get("/findings/{audit_id}")
async def get_audit_findings(audit_id: str):
    """Retrieve non-compliant findings and compliance score for a specific audit."""
    if audit_id in _AUDIT_RESULTS_CACHE:
        return _AUDIT_RESULTS_CACHE[audit_id]
    raise HTTPException(status_code=404, detail="Audit findings not found")
