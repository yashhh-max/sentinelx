"""
Unit tests for SOC Dashboard, Benchmark API, and Audit Replay API endpoints.
"""

import pytest


@pytest.mark.asyncio
async def test_soc_dashboard_endpoint(client):
    res = await client.get("/api/v1/soc/dashboard")
    assert res.status_code == 200
    data = res.json()

    assert "security_posture" in data
    assert data["security_posture"]["overall_compliance_score"] > 0
    assert "risk_distribution" in data
    assert "device_inventory" in data
    assert len(data["device_inventory"]) >= 4
    assert "top_risks" in data
    assert "agent_activity" in data
    assert "remediation_queue" in data
    assert "learning_activity" in data
    assert "audit_integrity" in data


@pytest.mark.asyncio
async def test_benchmark_api_endpoints(client):
    # Summary
    sum_res = await client.get("/api/v1/benchmark/summary")
    assert sum_res.status_code == 200
    sum_data = sum_res.json()
    assert sum_data["total_scenarios"] >= 30

    # Run
    run_res = await client.post("/api/v1/benchmark/run")
    assert run_res.status_code == 200

    # Cost
    cost_res = await client.get("/api/v1/benchmark/cost")
    assert cost_res.status_code == 200
    assert "nvidia/nemotron" in cost_res.json()["model"]

    # PDF Report
    pdf_res = await client.get("/api/v1/benchmark/report/pdf")
    assert pdf_res.status_code == 200
    assert "application/pdf" in pdf_res.headers["content-type"]
    assert len(pdf_res.content) > 100


@pytest.mark.asyncio
async def test_audit_replay_and_reset_endpoints(client):
    audit_id = "AUD-DEMO-001"

    # Replay timeline
    rep_res = await client.get(f"/api/v1/audits/{audit_id}/replay")
    assert rep_res.status_code == 200
    rep_data = rep_res.json()
    assert rep_data["audit_id"] == audit_id
    assert rep_data["total_steps"] == 12
    assert len(rep_data["steps"]) == 12
    assert rep_data["steps"][0]["node_id"] == "upload"
    assert rep_data["steps"][11]["node_id"] == "reporting"

    # Reset demo
    rst_res = await client.post(f"/api/v1/audits/{audit_id}/reset-demo")
    assert rst_res.status_code == 200
    assert rst_res.json()["status"] == "SUCCESS"
