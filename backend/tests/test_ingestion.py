"""Test IngestionAgent validation, SHA-256 calculation, and credential sanitization."""

import pytest
from app.agents.ingestion import IngestionAgent
from app.core.security import calculate_sha256


@pytest.mark.asyncio
async def test_ingestion_agent_valid_config():
    agent = IngestionAgent()
    content = "hostname core-router-01\nversion 15.4\nservice timestamps log datetime msec"
    
    result = await agent.execute({"filename": "router.cfg", "content": content}, audit_id="audit-ing-1")
    assert result.status == "completed"
    assert result.confidence == 1.0
    assert len(result.evidence_refs) == 1
    assert result.evidence_refs[0].startswith("EV-ING-")

    data = result.data
    assert data["filename"] == "router.cfg"
    assert data["line_count"] == 3
    assert data["sha256"] == calculate_sha256(content)
    assert data["sanitized"] is True
    assert data["status"] == "accepted"


@pytest.mark.asyncio
async def test_ingestion_agent_empty_content():
    agent = IngestionAgent()
    result = await agent.execute({"filename": "empty.cfg", "content": "   \n\t  "}, audit_id="audit-ing-2")
    assert result.status == "failed"
    assert result.confidence == 0.0
    assert "empty" in result.decision_summary.lower()


@pytest.mark.asyncio
async def test_ingestion_agent_sanitization():
    agent = IngestionAgent()
    content_with_secret = (
        "hostname edge-gw-01\n"
        "username admin password 7 0822455D0A16\n"
        "enable secret 5 $1$mERr$hx5rVt7rPNoS4wqbXKX7m0\n"
        "snmp-server community MySecretCommunityString RO\n"
    )
    result = await agent.execute({"filename": "edge.cfg", "content": content_with_secret}, audit_id="audit-ing-3")
    assert result.status == "completed"
    assert result.data["redaction_count"] >= 3
