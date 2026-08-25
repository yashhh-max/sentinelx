"""Test Reports and Audit Trail API endpoints."""

import pytest


@pytest.mark.asyncio
async def test_api_audit_trail_and_reports(client):
    audit_id = "test-api-audit-trail"

    # 1. Test verify-chain endpoint
    chain_res = await client.get(f"/api/v1/audits/{audit_id}/verify-chain")
    assert chain_res.status_code == 200
    chain_data = chain_res.json()
    assert chain_data["chain_intact"] is True
    assert chain_data["blocks_evaluated"] >= 1
    assert len(chain_data["genesis_hash"]) == 64

    # 2. Test generate reports endpoint
    rep_res = await client.post(
        "/api/v1/reports/generate",
        json={
            "audit_id": audit_id,
            "vendor": "Cisco",
            "filename": "edge-router.cfg",
            "compliance_score_pct": 20.0,
            "total_rules_evaluated": 5,
            "passed_rules_count": 1,
            "failed_rules_count": 4,
            "findings": []
        }
    )
    assert rep_res.status_code == 200
    rep_data = rep_res.json()
    assert rep_data["audit_id"] == audit_id

    # 3. Test get executive summary
    exec_res = await client.get(f"/api/v1/reports/{audit_id}/executive")
    assert exec_res.status_code == 200
    assert exec_res.json()["audit_id"] == audit_id

    # 4. Test export CSV
    csv_res = await client.get(f"/api/v1/reports/{audit_id}/export/csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]
