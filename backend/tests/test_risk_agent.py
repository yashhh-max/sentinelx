"""Test RiskAgent scoring, exposure weights, and explainable justifications."""

import pytest
from app.agents.risk import RiskAgent


@pytest.mark.asyncio
async def test_risk_agent_critical_finding():
    agent = RiskAgent()
    sample_findings = [
        {
            "finding_id": "fnd-01",
            "rule_id": "CIS-TELNET-002",
            "title": "Telnet Enabled on Edge Router",
            "severity": "CRITICAL",
            "field_path": "management.telnet.enabled",
        },
        {
            "finding_id": "fnd-02",
            "rule_id": "CIS-LOG-003",
            "title": "Missing Central Syslog Destination",
            "severity": "HIGH",
            "field_path": "logging.syslog_enabled",
        }
    ]

    result = await agent.execute(
        {
            "audit_id": "audit-risk-test",
            "findings": sample_findings,
            "device_criticality": "CRITICAL",
            "exposure": "INTERNET_FACING"
        },
        audit_id="audit-risk-test"
    )

    assert result.status == "completed"
    data = result.data
    assert data["highest_risk_score"] >= 8.5  # Critical exposure scales base score
    assert data["overall_posture_risk"] == "CRITICAL"
    assert len(data["assessments"]) == 2
    assert "explainable_justification" in data["assessments"][0]
