"""
Unit tests for Phase 9.1: Compliance Accuracy, Rule Applicability, Evidence Requirements,
Compensating Control Verification, and Error Attribution.
"""

import pytest
from app.compliance.models import RuleDefinition, FindingRecord, ComplianceAuditSummary
from app.compliance.engine import ComplianceEngine
from app.schemas.normalized_config import NormalizedSecurityConfig, ManagementSecurity, TelnetConfig, SSHConfig
from backend.benchmark.error_attribution import error_attributor, ErrorAttributor
from backend.benchmark.benchmark_runner import SentinelXEngine, BaselineEngine
from backend.benchmark.benchmark_scenarios import generate_benchmark_scenarios


def test_rule_applicability_vendor_scoping():
    engine = ComplianceEngine()

    cisco_rule = RuleDefinition(
        rule_id="CIS-AUTH-004",
        framework="CIS",
        title="Ensure AAA is enabled on Cisco",
        description="AAA new model",
        field_path="authentication.aaa_enabled",
        operator="eq",
        expected_value=True,
        severity="HIGH",
        supported_vendors=["Cisco"]
    )

    # Applicable on Cisco
    is_app_cisco, _ = engine.check_rule_applicability(cisco_rule, vendor="Cisco")
    assert is_app_cisco is True

    # NOT applicable on Juniper
    is_app_juniper, reason = engine.check_rule_applicability(cisco_rule, vendor="Juniper")
    assert is_app_juniper is False
    assert "scoped to ['Cisco']" in reason

    # NOT applicable on Vendor-X
    is_app_vx, _ = engine.check_rule_applicability(cisco_rule, vendor="Vendor-X")
    assert is_app_vx is False


def test_missing_evidence_insufficient_evidence_status():
    engine = ComplianceEngine()

    norm_cfg = NormalizedSecurityConfig()

    # Rule requiring positive boolean with missing field
    rule_syslog = RuleDefinition(
        rule_id="CIS-LOG-003",
        framework="CIS",
        title="Syslog Logging",
        description="Syslog server",
        field_path="logging.syslog_enabled",
        operator="eq",
        expected_value=True,
        severity="HIGH",
        evidence_required=True
    )

    # Empty config -> should evaluate to INSUFFICIENT_EVIDENCE
    is_passed, status = engine._evaluate_operator(None, rule_syslog.operator, rule_syslog.expected_value, evidence_required=True)
    assert is_passed is False
    assert status == "INSUFFICIENT_EVIDENCE"


def test_compliant_config_does_not_fail_on_absent_insecurity():
    engine = ComplianceEngine()

    # Telnet rule: expected_value = False
    is_passed, status = engine._evaluate_operator(None, "eq", False)
    assert is_passed is True
    assert status == "PASS"


def test_finding_deduplication():
    engine = ComplianceEngine()
    norm_cfg = NormalizedSecurityConfig(
        management=ManagementSecurity(
            telnet=TelnetConfig(enabled=True)
        )
    )

    summary = engine.evaluate(norm_cfg, framework="CIS", audit_id="dedup-test", vendor="Cisco")
    finding_rule_ids = [f.rule_id for f in summary.findings]

    # Unique rule IDs
    assert len(finding_rule_ids) == len(set(finding_rule_ids))


def test_error_attribution_and_confusion_matrix():
    attributor = ErrorAttributor()
    report = attributor.attribute_errors()

    assert report["total_scenarios_evaluated"] >= 30
    assert "per_rule_metrics" in report
    assert "CIS-SSH-001" in report["per_rule_metrics"]
    assert "CIS-TELNET-002" in report["per_rule_metrics"]
    assert "CIS-LOG-003" in report["per_rule_metrics"]

    # Rules should have high precision
    assert report["per_rule_metrics"]["CIS-SSH-001"]["precision"] == 100.0
    assert report["per_rule_metrics"]["CIS-AUTH-004"]["precision"] == 100.0


def test_phase9_1_compliance_precision_improvement():
    sentinelx = SentinelXEngine()
    scenarios = generate_benchmark_scenarios()

    total_tp = 0
    total_fp = 0

    for s in scenarios:
        out = sentinelx.run_scenario(s)
        gt_set = set(s.ground_truth.expected_findings)
        out_set = set(out.findings)

        total_tp += len(out_set.intersection(gt_set))
        total_fp += len(out_set.difference(gt_set))

    precision = (total_tp / (total_tp + total_fp) * 100.0) if (total_tp + total_fp) > 0 else 100.0
    assert precision >= 80.0  # Phase 9.1 & 10 maintain high precision!
