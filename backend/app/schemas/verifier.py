"""
Adversarial Verifier Schemas and False-Positive Challenge Contracts.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class VerificationOutcome(BaseModel):
    """Result of an adversarial challenge against a non-compliant finding."""
    finding_id: str
    rule_id: str
    title: str
    verification_status: str = Field(
        description="'CONFIRMED' | 'LIKELY_TRUE' | 'LIKELY_FALSE' | 'REQUIRES_HUMAN_REVIEW'"
    )
    confidence: float = Field(ge=0.0, le=1.0, description="Verification certainty score")
    challenge_hypothesis: str = Field(description="Adversarial hypothesis tested to disprove the finding")
    compensating_controls_detected: List[str] = Field(default_factory=list)
    verdict_rationale: str = Field(description="Explainable rationale confirming or challenging the finding")
    requires_human_review: bool = Field(default=False)


class VerifierInput(BaseModel):
    """Input payload for AdversarialVerifierAgent."""
    audit_id: str
    findings: List[Dict[str, Any]]
    normalized_config: Dict[str, Any]
    device_role: str = "WAN_EDGE_ROUTER"


class VerifierOutput(BaseModel):
    """Outcome of adversarial verification process across all findings."""
    audit_id: str
    total_findings_evaluated: int
    confirmed_count: int
    likely_true_count: int
    likely_false_count: int
    requires_review_count: int
    verdicts: List[VerificationOutcome] = Field(default_factory=list)
