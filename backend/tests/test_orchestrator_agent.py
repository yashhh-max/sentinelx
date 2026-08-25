"""Test OrchestratorAgent planning, delegation, and state machine transitions."""

import pytest
import os
from app.agents.orchestrator import OrchestratorAgent


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_orchestrator_cisco_audit():
    agent = OrchestratorAgent()
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")

    result = await agent.execute(
        {
            "filename": "edge-gw-01.cfg",
            "content": cisco_cfg,
            "framework": "CIS",
            "audit_id": "audit-orch-cisco",
            "device_criticality": "CRITICAL"
        },
        audit_id="audit-orch-cisco"
    )

    assert result.status == "completed"
    assert result.confidence == 1.0
    data = result.data
    assert data["vendor"] == "Cisco"
    assert data["platform"] == "IOS"
    assert data["compliance_score_pct"] < 50.0
    assert data["findings_critical"] >= 2
    assert len(data["evidence_refs"]) >= 3

    # Verify audit plan structure
    plan = data["audit_plan"]
    assert plan["audit_id"] == "audit-orch-cisco"
    assert len(plan["steps"]) == 7
    assert plan["steps"][0]["step_id"] == "ingestion"
    assert plan["steps"][0]["status"] == "completed"
    assert plan["steps"][4]["step_id"] == "compliance"
    assert plan["steps"][4]["status"] == "completed"
    assert plan["steps"][5]["step_id"] == "risk"
    assert plan["steps"][5]["status"] == "completed"
    assert plan["steps"][6]["step_id"] == "verifier"
    assert plan["steps"][6]["status"] == "completed"


@pytest.mark.asyncio
async def test_orchestrator_juniper_audit():
    agent = OrchestratorAgent()
    juniper_cfg = load_sample("juniper", "synthetic_juniper_srx_firewall.cfg")

    result = await agent.execute(
        {
            "filename": "srx-sec-01.cfg",
            "content": juniper_cfg,
            "framework": "CIS",
            "audit_id": "audit-orch-juniper",
            "device_criticality": "HIGH"
        },
        audit_id="audit-orch-juniper"
    )

    assert result.status == "completed"
    data = result.data
    assert data["vendor"] == "Juniper"
    assert data["compliance_score_pct"] >= 80.0
    assert data["findings_critical"] == 0


@pytest.mark.asyncio
async def test_orchestrator_aborts_on_empty_content():
    agent = OrchestratorAgent()
    result = await agent.execute(
        {
            "filename": "empty.cfg",
            "content": "   ",
            "framework": "CIS",
            "audit_id": "audit-orch-empty"
        },
        audit_id="audit-orch-empty"
    )
    assert result.status == "failed"
    assert "aborted" in result.decision_summary.lower()
