"""Test health check and root landing endpoints."""

import pytest


@pytest.mark.asyncio
async def test_root_endpoint(client):
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["project"] == "SentinelX"
    assert "Teach Once. Audit Forever." in data["tagline_primary"]
    assert data["sih_problem_id"] == "SIH26155"


@pytest.mark.asyncio
async def test_health_check_endpoint(client):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert data["version"].startswith("1.0.0")
    assert data["demo_mode"] is True
    assert "healthy" in data["database"]
