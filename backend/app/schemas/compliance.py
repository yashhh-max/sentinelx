"""
Schemas for Compliance Rules, Evaluation Outcomes, and Non-Compliant Findings.
"""

from typing import Any, List, Optional
from pydantic import BaseModel, Field


class ComplianceRuleSchema(BaseModel):
    """Schema for a deterministic compliance rule definition."""
    rule_id: str = Field(description="Unique ID, e.g. 'CIS-CISCO-1.1.1' or 'NIST-AC-17'")
    framework: str = Field(description="'CIS' | 'NIST' | 'STIG'")
    title: str
    description: str
    field_path: str = Field(description="Dotted path in normalized config, e.g. 'management.ssh.version'")
    operator: str = Field(description="'eq' | 'gte' | 'lte' | 'in' | 'not_in' | 'contains'")
    expected_value: Any = Field(description="Expected configuration value")
    severity: str = Field(description="'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'")
    reference_url: Optional[str] = None
    remediation_template: Optional[str] = None


class FindingSchema(BaseModel):
    """Schema for a non-compliant audit finding."""
    id: str
    rule_id: str
    framework: str
    title: str
    severity: str
    field_path: str
    current_value: Any
    expected_value: Any
    source_file: Optional[str] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    raw_evidence: Optional[str] = None
    evidence_ref: Optional[str] = None
    verifier_status: str = "UNVERIFIED"
    verifier_confidence: float = 1.0
    verifier_reasoning: Optional[str] = None
