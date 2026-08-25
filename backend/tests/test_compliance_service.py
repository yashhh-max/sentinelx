"""Test ComplianceService end-to-end audit execution and API endpoints."""

import pytest
import os
from app.services.compliance_service import ComplianceService


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_compliance_service_full_audit():
    service = ComplianceService()
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")

    result = await service.audit_configuration(
        content=cisco_cfg,
        filename="edge-gw-01.cfg",
        framework="CIS",
        audit_id="audit-full-test"
    )

    assert result["vendor"] == "Cisco"
    assert result["compliance_score_pct"] < 50.0
    assert result["failed_rules_count"] >= 4
    assert len(result["findings"]) >= 4


@pytest.mark.asyncio
async def test_api_compliance_evaluate_endpoint(client):
    juniper_cfg = load_sample("juniper", "synthetic_juniper_srx_firewall.cfg")
    response = await client.post(
        "/api/v1/compliance/evaluate",
        json={
            "content": juniper_cfg,
            "filename": "srx-sec-01.cfg",
            "framework": "CIS",
            "audit_id": "audit-api-juniper"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["vendor"] == "Juniper"
    assert data["compliance_score_pct"] >= 80.0
    assert data["findings_critical"] == 0

    # Test GET findings endpoint
    findings_res = await client.get(f"/api/v1/compliance/findings/{data['audit_id']}")
    assert findings_res.status_code == 200
    findings_data = findings_res.json()
    assert findings_data["audit_id"] == data["audit_id"]


@pytest.mark.asyncio
async def test_api_compliance_rules_endpoint(client):
    res = await client.get("/api/v1/compliance/rules?framework=CIS")
    assert res.status_code == 200
    rules = res.json()
    assert len(rules) >= 4
    assert any(r["rule_id"] == "CIS-SSH-001" for r in rules)
