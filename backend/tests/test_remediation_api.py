"""Test Remediation API endpoints and Human-in-the-loop approval gate."""

import pytest


@pytest.mark.asyncio
async def test_api_remediation_generate_and_approve(client):
    findings = [
        {
            "finding_id": "fnd-01",
            "rule_id": "CIS-TELNET-002",
            "title": "Telnet Enabled",
            "severity": "CRITICAL",
            "field_path": "management.telnet.enabled",
        }
    ]

    res = await client.post(
        "/api/v1/remediation/generate",
        json={
            "audit_id": "audit-api-remed-1",
            "vendor": "Cisco",
            "findings": findings
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["audit_id"] == "audit-api-remed-1"
    plan = data["remediation_plan"]
    assert len(plan["actions"]) == 1
    action_id = plan["actions"][0]["action_id"]

    # Test GET endpoint
    get_res = await client.get("/api/v1/remediation/audit-api-remed-1")
    assert get_res.status_code == 200
    assert get_res.json()["audit_id"] == "audit-api-remed-1"

    # Test Human Approval gate
    approve_res = await client.post(f"/api/v1/remediation/approve/{action_id}")
    assert approve_res.status_code == 200
    assert approve_res.json()["status"] == "APPROVED"
