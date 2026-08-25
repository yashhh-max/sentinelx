"""Test Orchestrator API endpoints."""

import pytest
import os


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_api_orchestrator_audit_and_plan(client):
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")
    response = await client.post(
        "/api/v1/orchestrator/audit",
        json={
            "filename": "edge-router.cfg",
            "content": cisco_cfg,
            "framework": "CIS",
            "audit_id": "audit-api-orch-1",
            "device_criticality": "CRITICAL"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["audit_id"] == "audit-api-orch-1"
    assert data["vendor"] == "Cisco"
    assert data["compliance_score_pct"] < 50.0

    # Retrieve execution plan
    plan_res = await client.get("/api/v1/orchestrator/audit/audit-api-orch-1/plan")
    assert plan_res.status_code == 200
    plan_data = plan_res.json()
    assert plan_data["audit_id"] == "audit-api-orch-1"
    assert len(plan_data["steps"]) == 7
