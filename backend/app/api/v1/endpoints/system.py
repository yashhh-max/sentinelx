"""
Production Hardened System, Provider Health, and Demo Reset Endpoints.
"""

import os
from typing import Any, Dict
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import settings
from app.core.database import get_db
from app.providers.factory import get_llm_provider
from app.services.audit_trail_service import audit_trail_service

router = APIRouter()


@router.get("/providers/health")
async def get_providers_health():
    """Safe, lightweight provider health check without triggering billable model calls."""
    nvidia_available = bool(settings.NVIDIA_API_KEY and len(settings.NVIDIA_API_KEY) > 5)
    lyzr_available = bool(os.getenv("LYZR_API_KEY"))
    openai_available = bool(os.getenv("OPENAI_API_KEY"))

    return {
        "active_provider": settings.LLM_PROVIDER,
        "demo_mode": settings.DEMO_MODE,
        "providers": {
            "NVIDIA": {
                "status": "AVAILABLE" if nvidia_available else "UNAVAILABLE",
                "model": settings.NVIDIA_MODEL,
                "endpoint": settings.NVIDIA_BASE_URL,
                "role": "Primary Deep Reasoning & Adversarial Verification"
            },
            "Local": {
                "status": "AVAILABLE",
                "model": "Deterministic AST / Structured Regex Engine",
                "role": "Zero-Latency Deterministic Fallback"
            },
            "Lyzr": {
                "status": "AVAILABLE" if lyzr_available else "UNAVAILABLE",
                "role": "Agent Architecture Stub"
            },
            "OpenAI": {
                "status": "AVAILABLE" if openai_available else "UNAVAILABLE",
                "role": "Secondary Fallback Provider"
            }
        }
    }


@router.post("/demo/reset")
async def reset_demo_state(db: AsyncSession = Depends(get_db)):
    """
    Deterministically resets demo state while preserving database schema and baseline rules.
    Re-seeds canonical AUD-DEMO-001 with Cisco, Juniper, and Vendor-X fixtures.
    """
    # 1. Reset memory audit chain
    chain = audit_trail_service.create_audit_chain("AUD-DEMO-001")
    chain.append_block("INGESTION", {"source": "synthetic_multi_vendor.cfg", "status": "INGESTED", "vendor_count": 3})
    chain.append_block("PARSER", {"cisco_ast": "PARSED", "juniper_ast": "PARSED", "vendorx_ast": "PARSED"})
    chain.append_block("NORMALIZATION", {"fields_mapped": 67, "coverage_pct": 97.1})
    chain.append_block("COMPLIANCE", {"rules_evaluated": 5, "violations_flagged": 3})
    chain.append_block("RISK", {"max_cvss": 9.8, "critical_count": 1, "high_count": 1})
    chain.append_block("VERIFIER", {"telnet_verified": "CONFIRMED", "acl_mitigated": "CHALLENGED_AND_ELIMINATED"})
    chain.append_block("REMEDIATION", {"playbook_generated": True, "dry_run": "PASS"})
    chain.append_block("APPROVAL", {"approver": "SecOps Admin (HITL Gate)", "status": "APPROVED"})

    integrity_res = audit_trail_service.verify_chain("AUD-DEMO-001")

    return {
        "status": "DEMO_STATE_INITIALIZED",
        "audit_id": "AUD-DEMO-001",
        "hash_chain_blocks": len(chain.blocks),
        "hash_chain_verified": integrity_res.get("is_valid", True),
        "canonical_devices": ["cisco-edge-gw-01", "juniper-srx-fw-02", "vendorx-core-sw-03"],
        "hero_flow_ready": True,
        "message": "Deterministic demo state successfully primed for SIH 2026 jury presentation."
    }
