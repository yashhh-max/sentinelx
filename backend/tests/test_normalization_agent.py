"""Test NormalizationAgent parameter mapping and contract adherence."""

import pytest
from app.agents.normalization import NormalizationAgent
from app.parsers.cisco_parser import CiscoParser


@pytest.mark.asyncio
async def test_normalization_agent_execution():
    agent = NormalizationAgent()
    cisco_parser = CiscoParser()
    cisco_content = "hostname edge-gw-01\nip ssh version 2\ntransport input ssh"
    parsed = cisco_parser.parse(cisco_content, filename="router.cfg")

    result = await agent.execute(
        {"vendor": "Cisco", "parsed_config": parsed.model_dump(), "filename": "router.cfg"},
        audit_id="audit-norm-1"
    )

    assert result.status == "completed"
    assert result.confidence == 1.0
    assert "EV-NORM-CISCO" in result.evidence_refs
    assert result.data["vendor"] == "Cisco"
    assert result.data["fields_normalized_count"] > 0
