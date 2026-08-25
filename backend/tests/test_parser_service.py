"""Test ParserService end-to-end orchestration and Configs API endpoints."""

import pytest
import os
from app.services.parser_service import ParserService


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_parser_service_end_to_end():
    service = ParserService()
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")

    result = await service.ingest_and_parse(
        content=cisco_cfg,
        filename="router.cfg",
        audit_id="audit-svc-1"
    )

    assert result["vendor"] == "Cisco"
    assert result["platform"] == "IOS"
    assert result["parser"] == "CiscoParser"
    assert result["line_count"] > 0
    assert len(result["sha256"]) == 64
    assert result["evidence_count"] > 0
    assert result["status"] == "parsed"


@pytest.mark.asyncio
async def test_api_config_ingest_endpoint(client):
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")
    response = await client.post(
        "/api/v1/configs/ingest",
        json={"content": cisco_cfg, "filename": "edge-router.cfg", "audit_id": "audit-api-1"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["vendor"] == "Cisco"
    assert data["parser"] == "CiscoParser"
    assert data["status"] == "parsed"

    # Test GET parsed config endpoint
    file_id = data["audit_file_id"]
    get_res = await client.get(f"/api/v1/configs/{file_id}")
    assert get_res.status_code == 200
    get_data = get_res.json()
    assert get_data["audit_file_id"] == file_id
    assert "normalized_config" in get_data


@pytest.mark.asyncio
async def test_api_sample_configs_list_and_content(client):
    res = await client.get("/api/v1/configs/samples")
    assert res.status_code == 200
    samples = res.json()
    assert len(samples) == 3

    # Fetch sample content
    sample_id = samples[0]["id"]
    content_res = await client.get(f"/api/v1/configs/samples/{sample_id}/content")
    assert content_res.status_code == 200
    content_data = content_res.json()
    assert "content" in content_data
    assert len(content_data["content"]) > 0
