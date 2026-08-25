"""
Deterministic Compliance Evaluation Engine.
Evaluates NormalizedSecurityConfig against CIS, NIST, and custom compliance benchmarks.
LLMs are never permitted to invent PASS/FAIL compliance outcomes.
"""

import re
import uuid
from typing import Any, Dict, List, Optional, Tuple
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

    def _evaluate_operator(self, current_val: Any, operator: str, expected_val: Any) -> bool:
        """
        Deterministically evaluates comparison logic.
        """
        op = operator.lower()

        if current_val is None:
            # If current value is missing/None, fails unless expecting None/False with 'eq'
            if op == "eq" and (expected_val is None or expected_val is False):
                return True
            return False

        try:
            if op in ["eq", "=="]:
                return current_val == expected_val
            elif op in ["neq", "!="]:
                return current_val != expected_val
            elif op in ["gte", ">="]:
                return float(current_val) >= float(expected_val)
            elif op in ["lte", "<="]:
                return float(current_val) <= float(expected_val)
            elif op in ["gt", ">"]:
                return float(current_val) > float(expected_val)
            elif op in ["lt", "<"]:
                return float(current_val) < float(expected_val)
            elif op == "in":
                if isinstance(expected_val, list):
                    return current_val in expected_val
                return str(current_val) in str(expected_val)
            elif op == "not_in":
                if isinstance(expected_val, list):
                    return current_val not in expected_val
                return str(current_val) not in str(expected_val)
            elif op == "contains":
                if isinstance(current_val, list):
                    return expected_val in current_val
                return str(expected_val) in str(current_val)
            elif op == "regex":
                return bool(re.search(str(expected_val), str(current_val), re.IGNORECASE))
            else:
                return False
        except Exception:
            return False

    def evaluate(
        self,
        normalized_config: NormalizedSecurityConfig,
        framework: str = "ALL",
        audit_id: str = "audit-default"
    ) -> ComplianceAuditSummary:
        """
        Execute deterministic evaluation of all applicable rules against normalized configuration.
        """
        rules = self.loader.get_rules_by_framework(framework)
        
        passed_count = 0
        failed_count = 0
        findings: List[FindingRecord] = []
        
        crit_count = 0
        high_count = 0
        med_count = 0
        low_count = 0

        for rule in rules:
            exists, current_val = self._get_nested_field(normalized_config, rule.field_path)
            is_passed = self._evaluate_operator(current_val, rule.operator, rule.expected_value)

            # Retrieve line-level evidence from evidence_map
            ev_meta = normalized_config.evidence_map.get(rule.field_path)
            source_file = ev_meta.source_file if ev_meta else "config.cfg"
            line_start = ev_meta.line_start if ev_meta else None
            line_end = ev_meta.line_end if ev_meta else None
            raw_evidence = "\n".join(ev_meta.raw_lines) if ev_meta and ev_meta.raw_lines else None
            evidence_ref = f"EV-{rule.rule_id}"

            if is_passed:
                passed_count += 1
            else:
                failed_count += 1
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
                )
                findings.append(finding)

        total = passed_count + failed_count
        score_pct = round((passed_count / total * 100.0), 1) if total > 0 else 0.0

        return ComplianceAuditSummary(
            audit_id=audit_id,
            framework=framework,
            total_rules_evaluated=total,
            passed_rules_count=passed_count,
            failed_rules_count=failed_count,
            compliance_score_pct=score_pct,
            findings_critical=crit_count,
            findings_high=high_count,
            findings_medium=med_count,
            findings_low=low_count,
            findings=findings,
        )


compliance_engine = ComplianceEngine()
