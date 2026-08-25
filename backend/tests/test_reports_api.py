"""Test Reports and Audit Trail API endpoints."""

import pytest


@pytest.mark.asyncio
async def test_api_audit_trail_and_reports(client):
    audit_id = "test-api-audit-trail"

    # 1. Test verify-chain endpoint
    chain_res = await client.get(f"/api/v1/audits/{audit_id}/verify-chain")
    assert chain_res.status_code == 200
    chain_data = chain_res.json()
    assert chain_data["valid"] is True
    assert chain_data["blocks_checked"] >= 1
    assert chain_data["first_invalid_block"] is None

    # 2. Test get trail endpoint
    trail_res = await client.get(f"/api/v1/audits/{audit_id}/trail")
    assert trail_res.status_code == 200
    trail_blocks = trail_res.json()
    assert len(trail_blocks) >= 1
    assert trail_blocks[0]["sequence_number"] == 1

    # 3. Test generate reports endpoint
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

    # 4. Test get executive summary
    exec_res = await client.get(f"/api/v1/reports/{audit_id}/executive")
    assert exec_res.status_code == 200
    assert exec_res.json()["audit_id"] == audit_id

    # 5. Test export CSV
    csv_res = await client.get(f"/api/v1/reports/{audit_id}/export/csv")
    assert csv_res.status_code == 200
    assert "text/csv" in csv_res.headers["content-type"]

    # 6. Test export JSON
    json_res = await client.get(f"/api/v1/reports/{audit_id}/export/json")
    assert json_res.status_code == 200
    assert json_res.json()["audit_metadata"]["audit_id"] == audit_id

    # 7. Test export PDF
    pdf_res = await client.get(f"/api/v1/reports/{audit_id}/export/pdf")
    assert pdf_res.status_code == 200
    assert "application/pdf" in pdf_res.headers["content-type"]
    assert len(pdf_res.content) > 100
