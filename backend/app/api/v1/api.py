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
    benchmark,
    soc,
    replay,
    system,
    copilot,
    management,
    search,
    notifications,
)

api_router = APIRouter()

api_router.include_router(health.router, tags=["Health & Telemetry"])
api_router.include_router(system.router, prefix="/system", tags=["System & Providers"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agent Runtime"])
api_router.include_router(workflow.router, prefix="/workflow", tags=["Workflow & Visualization"])
api_router.include_router(configs.router, prefix="/configs", tags=["Configurations"])
api_router.include_router(compliance.router, prefix="/compliance", tags=["Compliance & Policy Rules"])
api_router.include_router(orchestrator.router, prefix="/orchestrator", tags=["Audit Orchestrator"])
api_router.include_router(remediation.router, prefix="/remediation", tags=["Remediation & Rollbacks"])
api_router.include_router(training.router, prefix="/training", tags=["Adaptive Learning & Training"])
api_router.include_router(audit_trail.router, prefix="/audits", tags=["Tamper-Evident Audit Trail"])
api_router.include_router(reports.router, prefix="/reports", tags=["Compliance Reporting & Exports"])
api_router.include_router(benchmark.router, prefix="/benchmark", tags=["Empirical Benchmarking"])
api_router.include_router(soc.router, prefix="/soc", tags=["SOC Analytics Dashboard"])
api_router.include_router(replay.router, prefix="/audits", tags=["Audit Replay & Demo"])
api_router.include_router(copilot.router, prefix="/copilot", tags=["SentinelX Copilot Control Plane"])
api_router.include_router(management.router, prefix="/management", tags=["Enterprise Management Portal"])
api_router.include_router(search.router, prefix="/search", tags=["Global Unified Search"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
