"""
Compliance Rule Models and Evaluation Data Contracts.
Defines rule schemas, evaluation outcomes, scope applicability, and audit summary metrics.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RuleDefinition(BaseModel):
    """Deterministic compliance rule specification with vendor/platform scoping and evidence requirements."""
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
    supported_vendors: List[str] = Field(default_factory=lambda: ["ALL"], description="Supported vendor list, e.g. ['Cisco'], or ['ALL']")
    supported_platforms: List[str] = Field(default_factory=lambda: ["ALL"], description="Supported platforms, e.g. ['IOS', 'NX-OS']")
    required_fields: List[str] = Field(default_factory=list, description="Fields required to be present before evaluating rule")
    evidence_required: bool = Field(default=False, description="True if evidence is strictly mandatory for evaluation")
    exception_conditions: Dict[str, Any] = Field(default_factory=dict, description="Compensating control conditions")


class FindingRecord(BaseModel):
    """Compliance audit finding with complete lineage, scope, and verification verdicts."""
    finding_id: str
    rule_id: str
    framework: str
    title: str
    severity: str
    status: str = Field(default="FAIL", description="'PASS' | 'FAIL' | 'NOT_APPLICABLE' | 'INSUFFICIENT_EVIDENCE' | 'REQUIRES_HUMAN_REVIEW'")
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
    evaluation_basis: Optional[str] = None
    applicability: str = Field(default="APPLICABLE", description="'APPLICABLE' | 'NOT_APPLICABLE'")
    verifier_verdict: Optional[str] = Field(default="CONFIRMED", description="'CONFIRMED' | 'LIKELY_FALSE' | 'NOT_APPLICABLE' | 'REQUIRES_HUMAN_REVIEW'")


class ComplianceAuditSummary(BaseModel):
    """Comprehensive compliance evaluation outcome with multi-status categorization."""
    audit_id: str
    framework: str
    total_rules_evaluated: int
    passed_rules_count: int
    failed_rules_count: int
    not_applicable_rules_count: int = 0
    insufficient_evidence_rules_count: int = 0
    requires_review_rules_count: int = 0
    compliance_score_pct: float
    findings_critical: int
    findings_high: int
    findings_medium: int
    findings_low: int
    findings: List[FindingRecord] = Field(default_factory=list)
