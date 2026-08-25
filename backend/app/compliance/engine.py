"""
Deterministic Compliance Evaluation Engine.
Evaluates NormalizedSecurityConfig against CIS, NIST, and custom compliance benchmarks.
LLMs are never permitted to invent PASS/FAIL compliance outcomes.
Supports rule applicability scoping, insufficient evidence handling, and finding deduplication.
"""

import re
import uuid
from typing import Any, Dict, List, Optional, Tuple, Set
from app.compliance.models import RuleDefinition, FindingRecord, ComplianceAuditSummary
from app.compliance.rule_loader import rule_loader, RuleLoader
from app.schemas.normalized_config import NormalizedSecurityConfig


class ComplianceEngine:
    """
    Deterministic rule engine that validates normalized network security postures.
    """

    def __init__(self, loader: Optional[RuleLoader] = None):
        self.loader = loader or rule_loader

    def _get_nested_field(self, obj: Any, path: str) -> Tuple[bool, Any]:
        """
        Traverses a nested object or dict using dotted path syntax (e.g. 'management.ssh.version').
        Returns (exists: bool, value: Any).
        """
        parts = path.split(".")
        current = obj

        for part in parts:
            if current is None:
                return False, None
            if isinstance(current, dict):
                if part in current:
                    current = current[part]
                else:
                    return False, None
            elif hasattr(current, part):
                current = getattr(current, part)
            else:
                return False, None

        return True, current

    def check_rule_applicability(
        self,
        rule: RuleDefinition,
        vendor: Optional[str] = None,
        platform: Optional[str] = None,
    ) -> Tuple[bool, str]:
        """
        Validates if a compliance rule applies to a specific vendor/platform.
        Returns (is_applicable, reason).
        """
        if vendor:
            v_clean = vendor.strip().lower()
            sup_v = [v.strip().lower() for v in rule.supported_vendors]
            if "all" not in sup_v and not any(sv in v_clean or v_clean in sv for sv in sup_v):
                return False, f"Rule {rule.rule_id} is scoped to {rule.supported_vendors}; device is {vendor}"

        if platform and rule.supported_platforms:
            p_clean = platform.strip().lower()
            sup_p = [p.strip().lower() for p in rule.supported_platforms]
            if "all" not in sup_p and not any(sp in p_clean or p_clean in sp for sp in sup_p):
                return False, f"Rule {rule.rule_id} is scoped to platforms {rule.supported_platforms}; device is {platform}"

        return True, "APPLICABLE"

    def _evaluate_operator(
        self,
        current_val: Any,
        operator: str,
        expected_val: Any,
        evidence_required: bool = False
    ) -> Tuple[bool, str]:
        """
        Deterministically evaluates comparison logic.
        Returns (is_passed: bool, status: 'PASS' | 'FAIL' | 'INSUFFICIENT_EVIDENCE').
        """
        op = operator.lower()

        if current_val is None:
            if evidence_required:
                return False, "INSUFFICIENT_EVIDENCE"
            # If expecting False (e.g. Telnet disabled) and value is None -> not enabled -> PASS
            if op in ["eq", "=="] and (expected_val is False or expected_val is None):
                return True, "PASS"
            # If checking upper bound (e.g. timeout <= 900) and field is absent in snippet
            if op in ["lte", "<="]:
                return False, "INSUFFICIENT_EVIDENCE"
            # If checking version (e.g. ssh >= 2) and ssh version not in snippet
            if op in ["gte", ">="]:
                return False, "INSUFFICIENT_EVIDENCE"
            # If checking positive boolean (e.g. syslog == True) and field is absent
            if op in ["eq", "=="] and expected_val is True:
                # If explicitly False -> FAIL; if completely None -> INSUFFICIENT_EVIDENCE
                return False, "INSUFFICIENT_EVIDENCE"
            return False, "FAIL"

        try:
            if op in ["eq", "=="]:
                passed = (current_val == expected_val)
            elif op in ["neq", "!="]:
                passed = (current_val != expected_val)
            elif op in ["gte", ">="]:
                passed = (float(current_val) >= float(expected_val))
            elif op in ["lte", "<="]:
                val = float(current_val)
                exp = float(expected_val)
                # 0 or 999999 timeout represents disabled/infinite inactivity timeout -> security violation
                if val <= 0:
                    passed = False
                else:
                    passed = (val <= exp)
            elif op in ["gt", ">"]:
                passed = (float(current_val) > float(expected_val))
            elif op in ["lt", "<"]:
                passed = (float(current_val) < float(expected_val))
            elif op == "in":
                if isinstance(expected_val, list):
                    passed = (current_val in expected_val)
                else:
                    passed = (str(current_val) in str(expected_val))
            elif op == "not_in":
                if isinstance(expected_val, list):
                    passed = (current_val not in expected_val)
                else:
                    passed = (str(current_val) not in str(expected_val))
            elif op == "contains":
                if isinstance(current_val, list):
                    passed = (expected_val in current_val)
                else:
                    passed = (str(expected_val) in str(current_val))
            elif op == "regex":
                passed = bool(re.search(str(expected_val), str(current_val), re.IGNORECASE))
            else:
                passed = False

            return (passed, "PASS" if passed else "FAIL")
        except Exception:
            return (False, "FAIL")

    def evaluate(
        self,
        normalized_config: NormalizedSecurityConfig,
        framework: str = "ALL",
        audit_id: str = "audit-default",
        vendor: Optional[str] = None,
        platform: Optional[str] = None,
    ) -> ComplianceAuditSummary:
        """
        Execute deterministic evaluation of all applicable rules against normalized configuration.
        """
        rules = self.loader.get_rules_by_framework(framework)

        passed_count = 0
        failed_count = 0
        na_count = 0
        insufficient_count = 0
        findings: List[FindingRecord] = []
        seen_finding_keys: Set[str] = set()

        crit_count = 0
        high_count = 0
        med_count = 0
        low_count = 0

        for rule in rules:
            # 1. Applicability Scoping Check
            is_app, app_reason = self.check_rule_applicability(rule, vendor=vendor, platform=platform)
            if not is_app:
                na_count += 1
                continue

            # 2. Field Resolution
            exists, current_val = self._get_nested_field(normalized_config, rule.field_path)

            # 3. Deterministic Evaluation
            is_passed, eval_status = self._evaluate_operator(
                current_val,
                rule.operator,
                rule.expected_value,
                evidence_required=rule.evidence_required
            )

            # Retrieve line-level evidence from evidence_map
            ev_meta = normalized_config.evidence_map.get(rule.field_path)
            source_file = ev_meta.source_file if ev_meta else "config.cfg"
            line_start = ev_meta.line_start if ev_meta else None
            line_end = ev_meta.line_end if ev_meta else None
            raw_evidence = "\n".join(ev_meta.raw_lines) if ev_meta and ev_meta.raw_lines else None
            evidence_ref = f"EV-{rule.rule_id}"

            if is_passed and eval_status == "PASS":
                passed_count += 1
            elif eval_status == "INSUFFICIENT_EVIDENCE":
                insufficient_count += 1
            else:
                failed_count += 1
                # Deduplication key
                finding_key = f"{rule.rule_id}::{rule.field_path}"
                if finding_key in seen_finding_keys:
                    continue
                seen_finding_keys.add(finding_key)

                sev = rule.severity.upper()
                if sev == "CRITICAL":
                    crit_count += 1
                elif sev == "HIGH":
                    high_count += 1
                elif sev == "MEDIUM":
                    med_count += 1
                else:
                    low_count += 1

                finding = FindingRecord(
                    finding_id=f"fnd-{uuid.uuid4().hex[:8]}",
                    rule_id=rule.rule_id,
                    framework=rule.framework,
                    title=rule.title,
                    severity=rule.severity,
                    status="FAIL",
                    field_path=rule.field_path,
                    current_value=current_val,
                    expected_value=rule.expected_value,
                    source_file=source_file,
                    line_start=line_start,
                    line_end=line_end,
                    raw_evidence=raw_evidence,
                    evidence_ref=evidence_ref,
                    remediation_template=rule.remediation_template,
                    reference_url=rule.reference_url,
                    evaluation_basis=f"Operator '{rule.operator}' evaluated against value '{current_val}'",
                    applicability="APPLICABLE",
                    verifier_verdict="CONFIRMED",
                )
                findings.append(finding)

        total_evaluated = passed_count + failed_count
        score_pct = round((passed_count / total_evaluated * 100.0), 1) if total_evaluated > 0 else 100.0

        return ComplianceAuditSummary(
            audit_id=audit_id,
            framework=framework,
            total_rules_evaluated=total_evaluated,
            passed_rules_count=passed_count,
            failed_rules_count=failed_count,
            not_applicable_rules_count=na_count,
            insufficient_evidence_rules_count=insufficient_count,
            compliance_score_pct=score_pct,
            findings_critical=crit_count,
            findings_high=high_count,
            findings_medium=med_count,
            findings_low=low_count,
            findings=findings,
        )


compliance_engine = ComplianceEngine()
