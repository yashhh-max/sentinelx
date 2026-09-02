"""
SQLAlchemy models for Security Findings, Adversarial Verification, and Remediation Plans.
"""

from datetime import datetime, timezone
import uuid
from typing import Optional
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, Float, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class Finding(Base):
    __tablename__ = "findings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    audit_id: Mapped[str] = mapped_column(String(36), ForeignKey("audits.id"), index=True)
    rule_id: Mapped[str] = mapped_column(String(36), ForeignKey("compliance_rules.id"), index=True)
    status: Mapped[str] = mapped_column(String(30), default="FAIL", index=True)  # PASS, FAIL, ERROR, MANUAL_REVIEW
    severity: Mapped[str] = mapped_column(String(20), default="MEDIUM", index=True)  # LOW, MEDIUM, HIGH, CRITICAL
    
    # State inspection
    field_path: Mapped[str] = mapped_column(String(100))
    current_value: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    expected_value: Mapped[str] = mapped_column(String(255))
    
    # Line level evidence
    source_file: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    line_start: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    line_end: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    raw_evidence: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evidence_ref: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)  # e.g., EV-104
    
    # Adversarial Verification Result
    verifier_status: Mapped[str] = mapped_column(String(30), default="UNVERIFIED")  # CONFIRMED, LIKELY_TRUE, LIKELY_FALSE, REQUIRES_HUMAN_REVIEW
    verifier_confidence: Mapped[float] = mapped_column(Float, default=1.0)
    verifier_reasoning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    audit: Mapped["Audit"] = relationship("Audit", back_populates="findings")  # type: ignore # noqa: F821
    rule: Mapped["ComplianceRule"] = relationship("ComplianceRule", back_populates="findings")
    remediation_plan: Mapped[Optional["RemediationPlan"]] = relationship("RemediationPlan", back_populates="finding", uselist=False, cascade="all, delete-orphan")


class RemediationPlan(Base):
    __tablename__ = "remediation_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    finding_id: Mapped[str] = mapped_column(String(36), ForeignKey("findings.id"), unique=True, index=True)
    vendor: Mapped[str] = mapped_column(String(50))
    summary: Mapped[str] = mapped_column(Text)
    cli_commands: Mapped[str] = mapped_column(Text)  # Vendor-specific CLI commands
    verification_commands: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    rollback_commands: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    risk_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Human Approval state
    approval_status: Mapped[str] = mapped_column(String(30), default="PENDING")  # PENDING, APPROVED, REJECTED
    approved_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    approval_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    finding: Mapped[Finding] = relationship("Finding", back_populates="remediation_plan")
