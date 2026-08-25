"""Test deterministic ComplianceEngine and RuleLoader."""

import pytest
import os
from app.compliance.engine import ComplianceEngine
from app.compliance.rule_loader import RuleLoader
from app.parsers.cisco_parser import CiscoParser
from app.parsers.juniper_parser import JuniperParser


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_rule_loader():
    loader = RuleLoader()
    all_rules = loader.get_rules_by_framework("ALL")
    assert len(all_rules) >= 5

    cis_rules = loader.get_rules_by_framework("CIS")
    assert len(cis_rules) >= 4
    assert any(r.rule_id == "CIS-SSH-001" for r in cis_rules)
    assert any(r.rule_id == "CIS-TELNET-002" for r in cis_rules)


def test_cisco_insecure_baseline_compliance_failure():
    """
    Synthetic Cisco configuration contains:
    - SSH v1 (fails CIS-SSH-001)
    - Telnet active (fails CIS-TELNET-002)
    - No central syslog (fails CIS-LOG-003)
    - No AAA new-model (fails CIS-AUTH-004)
    """
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")
    cisco_parser = CiscoParser()
    normalized = cisco_parser.parse(cisco_cfg, filename="synthetic_cisco_ios_router.cfg")

    engine = ComplianceEngine()
    summary = engine.evaluate(normalized, framework="CIS", audit_id="test-cisco-cis")

    # Insecure baseline should fail controls
    assert summary.compliance_score_pct < 50.0
    assert summary.failed_rules_count >= 4
    assert summary.findings_critical >= 2  # SSHv1 and Telnet are CRITICAL

    # Verify specific findings and evidence
    finding_rule_ids = [f.rule_id for f in summary.findings]
    assert "CIS-SSH-001" in finding_rule_ids
    assert "CIS-TELNET-002" in finding_rule_ids
    assert "CIS-LOG-003" in finding_rule_ids
    assert "CIS-AUTH-004" in finding_rule_ids

    # Check evidence traceability
    ssh_finding = next(f for f in summary.findings if f.rule_id == "CIS-SSH-001")
    assert ssh_finding.current_value == 1
    assert ssh_finding.expected_value == 2
    assert ssh_finding.line_start is not None
    assert "ip ssh version 1" in ssh_finding.raw_evidence


def test_juniper_hardened_baseline_compliance_success():
    """
    Synthetic Juniper configuration contains:
    - SSH v2 (passes CIS-SSH-001)
    - Telnet disabled (passes CIS-TELNET-002)
    - Centralized syslog enabled (passes CIS-LOG-003)
    - Radius AAA configured (passes CIS-AUTH-004)
    """
    juniper_cfg = load_sample("juniper", "synthetic_juniper_srx_firewall.cfg")
    juniper_parser = JuniperParser()
    normalized = juniper_parser.parse(juniper_cfg, filename="synthetic_juniper_srx_firewall.cfg")

    engine = ComplianceEngine()
    summary = engine.evaluate(normalized, framework="CIS", audit_id="test-juniper-cis")

    # Hardened baseline should achieve high compliance pass rate
    assert summary.compliance_score_pct >= 80.0
    assert summary.findings_critical == 0  # Zero critical failures
