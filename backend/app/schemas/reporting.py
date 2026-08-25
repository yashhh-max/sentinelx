"""
Executive & Technical Compliance Reporting Schemas.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field


class ReportInput(BaseModel):
    """Input payload for ReportingAgent."""
    audit_id: str
    vendor: str = "Cisco"
    filename: str = "config.cfg"
    compliance_score_pct: float = 20.0
    total_rules_evaluated: int = 5
    passed_rules_count: int = 1
    failed_rules_count: int = 4
    findings: List[Dict[str, Any]] = Field(default_factory=list)
    overall_posture_risk: str = "CRITICAL"
    highest_risk_score: float = 9.8
    organization: str = "National Technical Research Organisation (NTRO)"
    frameworks: List[str] = Field(default_factory=lambda: ["CIS Benchmark v1.0", "NIST SP 800-53"])


class ExecutiveReport(BaseModel):
    """CISO-Ready high-level executive audit summary."""
    audit_id: str
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    organization: str = "National Technical Research Organisation (NTRO)"
    devices_audited: int = 1
    vendors: List[str] = Field(default_factory=lambda: ["Cisco"])
    frameworks: List[str] = Field(default_factory=lambda: ["CIS Benchmark", "NIST SP 800-53"])
    overall_compliance_score: float = Field(description="Percentage score, e.g. 86.0")
    critical_findings: int = 0
    high_findings: int = 0
    medium_findings: int = 0
    low_findings: int = 0
    top_risks: List[str] = Field(default_factory=list)
    recommended_priorities: List[str] = Field(default_factory=list)
    audit_integrity: str = Field(default="VERIFIED (Cryptographic SHA-256 Chain Intact)")
    summary: str
    executive_summary_markdown: str


class TechnicalReport(BaseModel):
    """Deep-dive technical report for SecOps engineers and compliance auditors."""
    audit_id: str
    device_details: Dict[str, Any] = Field(default_factory=dict)
    framework_results: Dict[str, Any] = Field(default_factory=dict)
    findings: List[Dict[str, Any]] = Field(default_factory=list)
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
    risk_assessments: List[Dict[str, Any]] = Field(default_factory=list)
    verification_results: List[Dict[str, Any]] = Field(default_factory=list)
    remediation_plans: List[Dict[str, Any]] = Field(default_factory=list)
    approval_history: List[Dict[str, Any]] = Field(default_factory=list)
    learned_mappings: List[Dict[str, Any]] = Field(default_factory=list)
    technical_report_markdown: str
    csv_export_content: str
    json_export_dict: Dict[str, Any]
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ReportOutput(BaseModel):
    """Structured report compilation returned by ReportingAgent."""
    report_id: str = Field(default_factory=lambda: f"rep-{uuid.uuid4().hex[:10]}")
    audit_id: str
    status: str = "COMPLETED"
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    executive_report: ExecutiveReport
    technical_report: TechnicalReport
