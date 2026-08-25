"""
FastAPI v1 Router aggregation.
"""

from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    agents,
    workflow,
    configs,
    compliance,
    orchestrator,
    remediation,
    training,
    audit_trail,
    reports,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health & Telemetry"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agent Runtime"])
api_router.include_router(workflow.router, prefix="/workflow", tags=["Workflow & Visualization"])
api_router.include_router(configs.router, prefix="/configs", tags=["Configurations"])
api_router.include_router(compliance.router, prefix="/compliance", tags=["Compliance & Policy Rules"])
api_router.include_router(orchestrator.router, prefix="/orchestrator", tags=["Audit Orchestrator"])
api_router.include_router(remediation.router, prefix="/remediation", tags=["Remediation & Rollbacks"])
api_router.include_router(training.router, prefix="/training", tags=["Adaptive Learning & Training"])
api_router.include_router(audit_trail.router, prefix="/audits", tags=["Tamper-Evident Audit Trail"])
api_router.include_router(reports.router, prefix="/reports", tags=["Compliance Reporting & Exports"])





