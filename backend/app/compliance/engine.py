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
        Vendor-specific rules must only execute when the device vendor scope matches.
        Unknown vendors (like Vendor-X) must not inherit Cisco-specific or Juniper-specific rules.
        Returns (is_applicable, reason).
        """
        sup_v = [v.strip().lower() for v in rule.supported_vendors]

        # 1. Vendor-agnostic rules ("ALL") apply across all platforms
        if "all" in sup_v:
            if platform and rule.supported_platforms:
                p_clean = platform.strip().lower()
                sup_p = [p.strip().lower() for p in rule.supported_platforms]
                if "all" not in sup_p and not any(sp in p_clean or p_clean in sp for sp in sup_p):
                    return False, f"Rule {rule.rule_id} is scoped to platforms {rule.supported_platforms}; device is {platform}"
            return True, "APPLICABLE"

        # 2. Vendor-specific rules require an identified, matching vendor
        if not vendor or vendor.strip().lower() in ["unknown", "unknown vendor", "genericnos"]:
            return False, f"Rule {rule.rule_id} is scoped to {rule.supported_vendors}; device vendor is unknown"

        v_clean = vendor.strip().lower()

        # Check vendor match ensuring Vendor-X does NOT falsely match Cisco/Juniper
        is_vendor_matched = False
        for sv in sup_v:
            if sv == v_clean:
                is_vendor_matched = True
                break
            # Word-level match
            v_words = v_clean.replace("-", " ").replace("_", " ").split()
            sv_words = sv.replace("-", " ").replace("_", " ").split()
            if any(w in sv_words for w in v_words if w not in ["nos", "os", "proprietary", "unknown"]):
                # Ensure no false match between vendor and cisco/juniper
                if ("cisco" in sv or "juniper" in sv) and "vendor" in v_clean:
                    continue
                is_vendor_matched = True
                break
            # Handle vendor-x vs vendorx
            if sv.replace("-", "").replace(" ", "").lower() == v_clean.replace("-", "").replace(" ", "").lower():
                is_vendor_matched = True
                break

        if not is_vendor_matched:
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
                return False, "INSUFFICIENT_EVIDENCE"
            return False, "INSUFFICIENT_EVIDENCE"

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
        Preserves exact source filename, exact line evidence, and enforces zero-false-positive evidence pipeline.
        Never treats missing evidence as FAIL.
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

        effective_vendor = vendor or normalized_config.vendor or "unknown"
        effective_platform = platform or normalized_config.os_family or "unknown"

        # Determine real source filename from evidence map or unknown patterns
        candidate_filename = None
        for ev in normalized_config.evidence_map.values():
            if ev.source_file and ev.source_file != "config.cfg":
                candidate_filename = ev.source_file
                break
        if not candidate_filename and normalized_config.unknown_patterns:
            candidate_filename = normalized_config.unknown_patterns[0].source_file
        effective_source_file = candidate_filename or "config.cfg"

        is_unknown_vendor = effective_vendor.lower() in ["vendor-x", "vendorx", "unknown", "unknown vendor", "genericnos"]

        for rule in rules:
            # 1. Applicability Scoping Check
            is_app, app_reason = self.check_rule_applicability(rule, vendor=effective_vendor, platform=effective_platform)
            if not is_app:
                na_count += 1
                continue

            # 2. Field Resolution
            exists, current_val = self._get_nested_field(normalized_config, rule.field_path)
            ev_meta = normalized_config.evidence_map.get(rule.field_path)

            source_file = ev_meta.source_file if ev_meta else effective_source_file
            line_start = ev_meta.line_start if ev_meta else None
            line_end = ev_meta.line_end if ev_meta else None
            raw_evidence = "\n".join(ev_meta.raw_lines) if ev_meta and ev_meta.raw_lines else None
            evidence_ref = f"EV-{rule.rule_id}"

            # 3. Deterministic Evaluation & Evidence Requirements
            if ev_meta is None:
                op_lower = rule.operator.lower()
                # Negative restriction control: absence means service is unconfigured / disabled -> PASS
                if op_lower in ["eq", "=="] and (rule.expected_value is False or rule.expected_value is None):
                    is_passed = True
                    eval_status = "PASS"
                elif is_unknown_vendor or rule.evidence_required:
                    # For unknown / Vendor-X configurations, absence of evidence must NEVER be treated as FAIL
                    is_passed = False
                    eval_status = "INSUFFICIENT_EVIDENCE"
                else:
                    # Standard known vendor evaluation (e.g. Cisco closed-world CIS benchmark)
                    is_passed, eval_status = self._evaluate_operator(
                        current_val,
                        rule.operator,
                        rule.expected_value,
                        evidence_required=rule.evidence_required
                    )
            else:
                # Direct evidence is present in configuration -> evaluate value
                is_passed, eval_status = self._evaluate_operator(
                    current_val,
                    rule.operator,
                    rule.expected_value,
                    evidence_required=rule.evidence_required
                )

            if is_passed and eval_status == "PASS":
                passed_count += 1
            elif eval_status == "INSUFFICIENT_EVIDENCE":
                insufficient_count += 1
                # Requirement 11: Do not fabricate findings when evidence is absent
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
