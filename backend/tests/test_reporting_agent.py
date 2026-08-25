"""Test ReportingAgent executive summary, technical report, CSV, and JSON generation."""

import pytest
from app.agents.reporting import ReportingAgent


@pytest.mark.asyncio
async def test_reporting_agent_deliverables_generation():
    agent = ReportingAgent()
    sample_findings = [
        {
            "finding_id": "fnd-01",
            "rule_id": "CIS-TELNET-002",
            "title": "Telnet Protocol Enabled",
            "severity": "CRITICAL",
            "current_value": True,
            "expected_value": False,
            "source_file": "edge-router.cfg",
            "line_start": 14,
            "evidence_ref": "EV-CIS-TELNET-002",
            "remediation_template": "transport input ssh"
        }
    ]

    result = await agent.execute(
        {
            "audit_id": "audit-rep-test-1",
            "vendor": "Cisco",
            "filename": "edge-router.cfg",
            "compliance_score_pct": 20.0,
            "total_rules_evaluated": 5,
            "passed_rules_count": 1,
            "failed_rules_count": 4,
            "findings": sample_findings,
            "overall_posture_risk": "CRITICAL",
            "highest_risk_score": 9.8,
        },
        audit_id="audit-rep-test-1"
    )

    assert result.status == "completed"
    data = result.data
    exec_rep = data["executive_report"]
    tech_rep = data["technical_report"]

    # Verify Executive Summary
    assert exec_rep["overall_compliance_score"] == 20.0
    assert exec_rep["critical_findings"] == 1
    assert "VERIFIED" in exec_rep["audit_integrity"]
    assert "CIS-TELNET-002" in exec_rep["executive_summary_markdown"]

    # Verify Technical Report & CSV Export
    assert "Audit ID,Device,Vendor,Framework" in tech_rep["csv_export_content"]
    assert "CIS-TELNET-002" in tech_rep["csv_export_content"]
    assert tech_rep["json_export_dict"]["audit_metadata"]["compliance_score_pct"] == 20.0
