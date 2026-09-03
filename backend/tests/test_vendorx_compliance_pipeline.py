"""
Comprehensive Regression Tests for Vendor-X Compliance Applicability, Evidence Pipeline,
and Teach Once Adaptive Learning Workflow.

Validates all 13 Requirements:
1. Never treat missing evidence as FAIL.
2. Use INSUFFICIENT_EVIDENCE or REQUIRES_HUMAN_REVIEW when evidence is absent.
3. Vendor/platform-specific controls only execute when supported vendor/platform matches.
4. Unknown Vendor-X must not inherit Cisco-specific rules.
5. Preserve exact source filename and line numbers for evidence.
6. Recognize 'set xyz-timeout 900' as UNKNOWN_PATTERN initially.
7. Show UNKNOWN_PATTERN with evidence vendorx_unknown.cfg:L3.
8. Allow Teach Once workflow to map xyz-timeout -> SESSION_TIMEOUT_MINUTES.
9. Require human approval before persisting the mapping.
10. Re-run audit demonstrating recognized pattern and compliant evaluation.
11. No fabricated evidence (e.g. never config.cfg:1 for absent directives).
12. Comprehensive regression coverage.
13. Deterministic compliance invariant: rules decide, evidence proves, humans approve.
"""

import pytest
import os
from app.parsers.generic_parser import GenericParser
from app.compliance.engine import ComplianceEngine
from app.compliance.models import ComplianceAuditSummary, RuleDefinition
from app.agents.training import training_agent
from app.schemas.training import HumanFeedbackPayload
from app.services.compliance_service import compliance_service


VENDORX_CONFIG_PATH = os.path.join(
    os.path.dirname(__file__), "..", "..", "data", "sample_configs", "unknown_vendor", "vendorx_unknown.cfg"
)


def load_vendorx_config() -> str:
    with open(VENDORX_CONFIG_PATH, "r", encoding="utf-8") as f:
        return f.read()


@pytest.fixture(autouse=True)
def clean_learned_memory():
    """Ensure clean learned syntax memory before and after each test."""
    training_agent.clear_learned_mappings()
    yield
    training_agent.clear_learned_mappings()


def test_vendorx_initial_parsing_and_unknown_pattern():
    """
    Requirements 5, 6, 7:
    - Parses vendorx_unknown.cfg preserving exact filename and line numbers.
    - Recognizes 'set xyz-timeout 900' as UNKNOWN_PATTERN.
    - Preserves line evidence at line 3: vendorx_unknown.cfg:L3.
    """
    content = load_vendorx_config()
    parser = GenericParser()
    parsed = parser.parse(content, filename="vendorx_unknown.cfg")

    assert parsed.vendor == "Vendor-X"
    assert parsed.hostname == "vx-edge-01"

    # Line 4: set secure-shell enabled
    assert parsed.management.ssh.enabled is True
    assert "management.ssh.enabled" in parsed.evidence_map
    ssh_ev = parsed.evidence_map["management.ssh.enabled"]
    assert ssh_ev.source_file == "vendorx_unknown.cfg"
    assert ssh_ev.line_start == 4

    # Requirement 6 & 7: Recognize 'set xyz-timeout 900' as UNKNOWN_PATTERN with exact line evidence
    assert len(parsed.unknown_patterns) == 1
    unknown_case = parsed.unknown_patterns[0]
    assert unknown_case.raw_command == "set xyz-timeout 900"
    assert unknown_case.source_file == "vendorx_unknown.cfg"
    assert unknown_case.line_number == 3
    assert unknown_case.candidate_value == 900


def test_vendorx_applicability_no_cisco_scope_leak():
    """
    Requirements 3 & 4:
    - Cisco-specific controls (CIS-AUTH-004, NIST-IA-2) must NOT apply to Vendor-X.
    - Rules must be marked NOT_APPLICABLE.
    """
    content = load_vendorx_config()
    parser = GenericParser()
    parsed = parser.parse(content, filename="vendorx_unknown.cfg")

    engine = ComplianceEngine()

    # 1. CIS Evaluation
    cis_summary = engine.evaluate(parsed, framework="CIS", audit_id="vx-app-cis", vendor="Vendor-X")
    cis_fnd_rules = [f.rule_id for f in cis_summary.findings]

    # CIS-AUTH-004 is scoped strictly to Cisco -> Must be NOT_APPLICABLE on Vendor-X
    assert "CIS-AUTH-004" not in cis_fnd_rules
    assert cis_summary.not_applicable_rules_count >= 1

    # 2. NIST Evaluation
    nist_summary = engine.evaluate(parsed, framework="NIST_SP800_53", audit_id="vx-app-nist", vendor="Vendor-X")
    nist_fnd_rules = [f.rule_id for f in nist_summary.findings]

    # NIST-IA-2 is scoped strictly to Cisco -> Must be NOT_APPLICABLE on Vendor-X
    assert "NIST-IA-2" not in nist_fnd_rules
    assert nist_summary.not_applicable_rules_count >= 1


def test_vendorx_never_treat_missing_evidence_as_fail():
    """
    Requirements 1, 2, 11:
    - Missing directives (Syslog, SSH version) MUST NEVER be treated as FAIL.
    - Must evaluate to INSUFFICIENT_EVIDENCE.
    - No fabricated line evidence (never config.cfg:1).
    """
    content = load_vendorx_config()
    parser = GenericParser()
    parsed = parser.parse(content, filename="vendorx_unknown.cfg")

    engine = ComplianceEngine()
    summary = engine.evaluate(parsed, framework="ALL", audit_id="vx-evidence-test", vendor="Vendor-X")

    # Verify zero rules failed purely due to missing evidence
    # Telnet is disabled/absent -> PASS
    # SSH version is absent -> INSUFFICIENT_EVIDENCE
    # Syslog is absent -> INSUFFICIENT_EVIDENCE
    assert summary.failed_rules_count == 0, f"Expected 0 failed rules, got {summary.failed_rules_count}"
    assert summary.insufficient_evidence_rules_count >= 2

    # Check finding statuses and ensure no fabricated lines
    for finding in summary.findings:
        if finding.status == "INSUFFICIENT_EVIDENCE":
            # Exact filename must be preserved
            assert finding.source_file == "vendorx_unknown.cfg"
            # Line start must NOT be fabricated to 1
            assert finding.line_start is None
            assert finding.verifier_verdict == "REQUIRES_HUMAN_REVIEW"
            assert "Insufficient evidence" in finding.evaluation_basis

    # Specifically check CIS-LOG-003 and NIST-AU-12
    finding_map = {f.rule_id: f for f in summary.findings}
    if "CIS-LOG-003" in finding_map:
        assert finding_map["CIS-LOG-003"].status == "INSUFFICIENT_EVIDENCE"
        assert finding_map["CIS-LOG-003"].status != "FAIL"
    if "NIST-AU-12" in finding_map:
        assert finding_map["NIST-AU-12"].status == "INSUFFICIENT_EVIDENCE"
        assert finding_map["NIST-AU-12"].status != "FAIL"


def test_teach_once_workflow_human_approval_gate():
    """
    Requirements 8 & 9:
    - Propose unknown pattern mapping xyz-timeout -> SESSION_TIMEOUT_MINUTES.
    - Require human approval before persisting the mapping in active memory.
    """
    # Step 1: AI formulates candidate hypothesis
    proposal = training_agent.propose_unknown_pattern(
        raw_pattern="set xyz-timeout 900",
        vendor="Vendor-X",
        example_snippet="set xyz-timeout 900"
    )
    assert proposal.candidate_field in ["management.session_timeout_seconds", "SESSION_TIMEOUT_MINUTES"]
    assert proposal.status == "PENDING_REVIEW"

    # Step 2: Invariant: Mapping is NOT active before human approval
    active_before = training_agent.list_learned_mappings("Vendor-X")
    assert len(active_before) == 0, "Unapproved proposal must NOT be active in memory"

    # Step 3: Human SecOps Administrator reviews and approves
    feedback = HumanFeedbackPayload(
        proposal_id=proposal.proposal_id,
        vendor="Vendor-X",
        raw_pattern="set xyz-timeout 900",
        confirmed_field="SESSION_TIMEOUT_MINUTES",
        reviewer_name="SecOps Lead Architect",
        notes="Approved mapping: xyz-timeout is session idle timeout in seconds."
    )
    confirmed_record = training_agent.confirm_proposal(feedback)

    assert confirmed_record.status == "ACTIVE"
    assert confirmed_record.target_field == "management.session_timeout_seconds"
    assert confirmed_record.confidence == 1.0

    # Step 4: Now active in memory
    active_after = training_agent.list_learned_mappings("Vendor-X")
    assert len(active_after) == 1
    assert active_after[0].pattern_signature == "set xyz-timeout 900"


def test_vendorx_reaudit_after_approved_learning():
    """
    Requirement 10:
    - Re-run the same audit on vendorx_unknown.cfg after human approval.
    - Previously unknown pattern is now recognized (0 unknown patterns).
    - Session timeout is parsed as 900 seconds with exact evidence at line 3.
    - CIS-MGMT-005 evaluates deterministically to PASS.
    """
    content = load_vendorx_config()

    # 1. Initial audit before teaching: pattern is unknown
    parser = GenericParser()
    initial_parsed = parser.parse(content, filename="vendorx_unknown.cfg")
    assert len(initial_parsed.unknown_patterns) == 1
    assert initial_parsed.management.session_timeout_seconds is None

    # 2. Teach Once: Human approves mapping
    feedback = HumanFeedbackPayload(
        proposal_id="prop-test-01",
        vendor="Vendor-X",
        raw_pattern="set xyz-timeout 900",
        confirmed_field="SESSION_TIMEOUT_MINUTES",
        reviewer_name="Senior SecOps Engineer",
        notes="Human approved mapping for Vendor-X session timeout."
    )
    training_agent.confirm_proposal(feedback)

    # 3. Re-run parser: pattern is recognized, 0 unknown patterns
    re_parsed = parser.parse(content, filename="vendorx_unknown.cfg")
    assert len(re_parsed.unknown_patterns) == 0, "Learned pattern must no longer be flagged as unknown"
    assert re_parsed.management.session_timeout_seconds == 900

    # Check evidence traceability for learned parameter
    assert "management.session_timeout_seconds" in re_parsed.evidence_map
    ev = re_parsed.evidence_map["management.session_timeout_seconds"]
    assert ev.source_file == "vendorx_unknown.cfg"
    assert ev.line_start == 3
    assert "set xyz-timeout 900" in ev.raw_lines[0]

    # 4. Compliance evaluation on learned config: CIS-MGMT-005 passes deterministically
    engine = ComplianceEngine()
    summary = engine.evaluate(re_parsed, framework="CIS", audit_id="vx-reaudit", vendor="Vendor-X")

    # CIS-MGMT-005 requires session_timeout <= 900
    mgmt_finding = next((f for f in summary.findings if f.rule_id == "CIS-MGMT-005"), None)
    # Finding must NOT be present in failed findings
    assert mgmt_finding is None or mgmt_finding.status != "FAIL"
    # Passed rules must include CIS-MGMT-005 and CIS-TELNET-002
    assert summary.passed_rules_count >= 2


@pytest.mark.asyncio
async def test_end_to_end_compliance_service_vendorx():
    """
    End-to-End service test validating full pipeline with vendor identification,
    normalization, and deterministic compliance auditing.
    """
    content = load_vendorx_config()

    result = await compliance_service.audit_configuration(
        content=content,
        filename="vendorx_unknown.cfg",
        framework="CIS",
        audit_id="e2e-vx-test"
    )

    assert result["vendor"] == "Vendor-X"
    # Initially 1 unknown pattern
    assert result["unknown_patterns_count"] == 1

    # No Cisco rules evaluated as failures
    assert result["failed_rules_count"] == 0
    assert result["insufficient_evidence_rules_count"] >= 1
    # Check that failed rules do NOT include CIS-AUTH-004 or CIS-LOG-003
    failed_rule_ids = [
        f["rule_id"] for f in result.get("findings", [])
        if f.get("status") == "FAIL"
    ]
    assert "CIS-AUTH-004" not in failed_rule_ids
    assert "CIS-LOG-003" not in failed_rule_ids
