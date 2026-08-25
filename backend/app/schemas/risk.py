"""
Contextual Risk Analysis Schemas and CVSS-Weighted Impact Models.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RiskFactors(BaseModel):
    """Contextual multipliers influencing the raw finding severity."""
    base_severity: str = Field(description="'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'")
    likelihood: float = Field(ge=0.0, le=1.0, description="Probability of exploitation")
    exposure: str = Field(default="INTERNET_FACING", description="'INTERNAL' | 'DMZ' | 'INTERNET_FACING' | 'MANAGEMENT_ONLY'")
    asset_criticality: str = Field(default="HIGH", description="'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'")
    business_impact: str = Field(default="HIGH", description="'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'")


class RiskAssessment(BaseModel):
    """Contextual risk score for an individual non-compliant finding."""
    finding_id: str
    rule_id: str
    title: str
    risk_score: float = Field(ge=0.0, le=10.0, description="Explainable CVSS-aligned risk score from 0.0 to 10.0")
    overall_risk_level: str = Field(description="'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL'")
    risk_factors: RiskFactors
    explainable_justification: str = Field(description="Step-by-step mathematical reasoning behind the risk score")


class RiskInput(BaseModel):
    """Input payload for RiskAgent."""
    audit_id: str
    findings: List[Dict[str, Any]]
    device_criticality: str = "HIGH"
    environment: str = "production"
    exposure: str = "INTERNET_FACING"


class RiskOutput(BaseModel):
    """Structured risk analysis summary returned by RiskAgent."""
    audit_id: str
    highest_risk_score: float
    average_risk_score: float
    critical_risks_count: int
    high_risks_count: int
    medium_risks_count: int
    low_risks_count: int
    assessments: List[RiskAssessment] = Field(default_factory=list)
    overall_posture_risk: str = "HIGH"
