"""
Executive & Technical Compliance Reporting Schemas.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class ReportInput(BaseModel):
    """Input payload for ReportingAgent."""
    audit_id: str
    vendor: str = "Cisco"
    filename: str = "config.cfg"
    compliance_score_pct: float
    total_rules_evaluated: int
    passed_rules_count: int
    failed_rules_count: int
    findings: List[Dict[str, Any]] = Field(default_factory=list)
    overall_posture_risk: str = "HIGH"
    highest_risk_score: float = 9.8


class ExecutiveReport(BaseModel):
    """CISO-Ready high-level executive audit summary."""
    audit_id: str
    title: str
    target_device: str
    compliance_score_pct: float
    posture_status: str
    executive_summary_markdown: str
    key_risk_drivers: List[str]
    strategic_recommendations: List[str]
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class TechnicalReport(BaseModel):
    """Deep-dive technical report for SecOps engineers and compliance auditors."""
    audit_id: str
    technical_report_markdown: str
    csv_export_content: str
    json_export_dict: Dict[str, Any]
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ReportOutput(BaseModel):
    """Structured report compilation returned by ReportingAgent."""
    audit_id: str
    executive_report: ExecutiveReport
    technical_report: TechnicalReport
