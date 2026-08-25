"""Test ComplianceAgent orchestration, scoring, and telemetry."""

import pytest
from app.agents.compliance import ComplianceAgent
from app.parsers.cisco_parser import CiscoParser


@pytest.mark.asyncio
async def test_compliance_agent_execution():
    agent = ComplianceAgent()
    cisco_parser = CiscoParser()
    cisco_content = (
        "hostname edge-gw-01\n"
        "version 15.4\n"
        "ip ssh version 1\n"
        "line vty 0 4\n"
        " transport input telnet\n"
    )
    parsed = cisco_parser.parse(cisco_content, filename="router.cfg")

    result = await agent.execute(
        {"normalized_config": parsed.model_dump(), "framework": "CIS", "audit_id": "audit-comp-1"},
        audit_id="audit-comp-1"
    )

    assert result.status == "completed"
    assert result.confidence == 1.0
    assert len(result.tool_calls) == 1
    assert result.tool_calls[0].tool_name == "evaluate_compliance_rules"

    data = result.data
    assert data["compliance_score_pct"] < 50.0
    assert data["failed_rules_count"] >= 2
    assert data["findings_critical"] >= 2
    assert len(data["findings"]) >= 2
