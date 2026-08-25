"""Test Adaptive Learning API endpoints."""

import pytest


@pytest.mark.asyncio
async def test_api_training_endpoints(client):
    # 1. List proposals
    prop_res = await client.get("/api/v1/training/proposals")
    assert prop_res.status_code == 200
    proposals = prop_res.json()
    assert len(proposals) >= 1
    prop_id = proposals[0]["proposal_id"]

    # 2. Confirm proposal
    confirm_res = await client.post(
        "/api/v1/training/confirm",
        json={
            "proposal_id": prop_id,
            "vendor": "Vendor-X",
            "raw_pattern": "set xyz-timeout 900",
            "confirmed_field": "management.session_timeout_seconds",
            "reviewer_name": "Auditor",
            "notes": "Approved via API test"
        }
    )
    assert confirm_res.status_code == 200
    confirm_data = confirm_res.json()
    assert confirm_data["status"] == "ACTIVE"

    # 3. List active learned mappings
    map_res = await client.get("/api/v1/training/mappings?vendor=Vendor-X")
    assert map_res.status_code == 200
    mappings = map_res.json()
    assert len(mappings) >= 1
    assert mappings[0]["target_field"] == "management.session_timeout_seconds"
