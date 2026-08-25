"""Test AdversarialVerifierAgent challenging findings and eliminating false positives."""

import pytest
from app.agents.verifier import AdversarialVerifierAgent


@pytest.mark.asyncio
async def test_verifier_confirms_unmitigated_telnet():
    agent = AdversarialVerifierAgent()
    unmitigated_findings = [
        {
            "finding_id": "fnd-01",
            "rule_id": "CIS-TELNET-002",
            "title": "Telnet Protocol Enabled",
            "severity": "CRITICAL",
            "field_path": "management.telnet.enabled",
        }
    ]
    norm_cfg = {
        "management": {"telnet": {"enabled": True}, "access_class_applied": False}
    }

    result = await agent.execute(
        {
            "audit_id": "audit-verif-test",
            "findings": unmitigated_findings,
            "normalized_config": norm_cfg,
            "device_role": "WAN_EDGE_ROUTER"
        },
        audit_id="audit-verif-test"
    )

    assert result.status == "completed"
    data = result.data
    assert data["confirmed_count"] == 1
    assert data["verdicts"][0]["verification_status"] == "CONFIRMED"
    assert "No compensating" in data["verdicts"][0]["verdict_rationale"]


@pytest.mark.asyncio
async def test_verifier_challenges_mitigated_telnet_with_acl():
    agent = AdversarialVerifierAgent()
    findings = [
        {
            "finding_id": "fnd-01",
            "rule_id": "CIS-TELNET-002",
            "title": "Telnet Protocol Enabled",
            "severity": "CRITICAL",
            "field_path": "management.telnet.enabled",
        }
    ]
    # Mitigated with access-class ACL
    norm_cfg = {
        "management": {"telnet": {"enabled": True}, "access_class_applied": True}
    }

    result = await agent.execute(
        {
            "audit_id": "audit-verif-mitigated",
            "findings": findings,
            "normalized_config": norm_cfg,
            "device_role": "WAN_EDGE_ROUTER"
        },
        audit_id="audit-verif-mitigated"
    )

    assert result.status == "completed"
    data = result.data
    assert data["likely_false_count"] == 1
    assert data["verdicts"][0]["verification_status"] == "LIKELY_FALSE"
    assert len(data["verdicts"][0]["compensating_controls_detected"]) > 0
