"""
Compliance Rule Models and Evaluation Data Contracts.
Defines rule schemas, evaluation outcomes, and audit summary metrics.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RuleDefinition(BaseModel):
    """Deterministic compliance rule specification."""
    rule_id: str = Field(description="Unique ID, e.g. 'CIS-SSH-001'")
    framework: str = Field(description="'CIS' | 'NIST_SP800_53' | 'STIG'")
    title: str
    description: str
    field_path: str = Field(description="Dotted path in NormalizedSecurityConfig, e.g. 'management.ssh.version'")
    operator: str = Field(description="'eq' | 'neq' | 'gte' | 'lte' | 'gt' | 'lt' | 'in' | 'not_in' | 'contains' | 'regex'")
    expected_value: Any = Field(description="Target compliant value")
    severity: str = Field(description="'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'")
    reference_url: Optional[str] = None
    remediation_template: Optional[str] = None


class FindingRecord(BaseModel):
    """Non-compliant or manual-review audit finding."""
    finding_id: str
    rule_id: str
    framework: str
    title: str
    severity: str
    status: str = Field(default="FAIL", description="'PASS' | 'FAIL' | 'ERROR'")
    field_path: str
    current_value: Any
    expected_value: Any
    source_file: Optional[str] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    raw_evidence: Optional[str] = None
    evidence_ref: Optional[str] = None
    remediation_template: Optional[str] = None
    reference_url: Optional[str] = None


class ComplianceAuditSummary(BaseModel):
    """Comprehensive compliance evaluation outcome."""
    audit_id: str
    framework: str
    total_rules_evaluated: int
    passed_rules_count: int
    failed_rules_count: int
    compliance_score_pct: float
    findings_critical: int
    findings_high: int
    findings_medium: int
    findings_low: int
    findings: List[FindingRecord] = Field(default_factory=list)
