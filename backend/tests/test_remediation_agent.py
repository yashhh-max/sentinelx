"""Test RemediationAgent CLI generation, rollback scripts, and impact predictions."""

import pytest
from app.agents.remediation import RemediationAgent


@pytest.mark.asyncio
async def test_remediation_agent_cisco_generation():
    agent = RemediationAgent()
    sample_findings = [
        {
            "finding_id": "fnd-telnet",
            "rule_id": "CIS-TELNET-002",
            "title": "Telnet Protocol Enabled",
            "severity": "CRITICAL",
            "field_path": "management.telnet.enabled",
        },
        {
            "finding_id": "fnd-ssh",
            "rule_id": "CIS-SSH-001",
            "title": "SSH Protocol Version 1",
            "severity": "CRITICAL",
            "field_path": "management.ssh.version",
        },
        {
            "finding_id": "fnd-aaa",
            "rule_id": "CIS-AUTH-004",
            "title": "AAA Authentication Disabled",
            "severity": "HIGH",
            "field_path": "authentication.aaa_enabled",
        }
    ]

    result = await agent.execute(
        {
            "audit_id": "audit-remed-test",
            "vendor": "Cisco",
            "findings": sample_findings,
        },
        audit_id="audit-remed-test"
    )

    assert result.status == "completed"
    data = result.data
    plan = data["remediation_plan"]
    assert plan["total_actions"] == 3
    assert "transport input ssh" in plan["combined_script"]
    assert "transport input telnet ssh" in plan["combined_rollback_script"]
    assert "ip ssh version 2" in plan["combined_script"]
    assert "ip ssh version 1" in plan["combined_rollback_script"]
    assert "aaa new-model" in plan["combined_script"]
    assert "no aaa new-model" in plan["combined_rollback_script"]

    # Telnet should trigger session disconnect prediction
    telnet_act = next(a for a in plan["actions"] if a["rule_id"] == "CIS-TELNET-002")
    assert telnet_act["disconnects_active_sessions"] is True
    assert telnet_act["requires_human_approval"] is True
    assert len(telnet_act["prerequisites"]) > 0
