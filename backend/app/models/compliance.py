"""
SQLAlchemy models for Compliance Rules and Evaluations.
"""

from datetime import datetime, timezone
import uuid
from typing import Optional, List
from sqlalchemy import String, Text, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class ComplianceRule(Base):
    __tablename__ = "compliance_rules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    rule_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)  # e.g., "CIS-CISCO-1.1.1"
    framework: Mapped[str] = mapped_column(String(50), index=True)  # CIS, NIST_SP800_53, STIG
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    field_path: Mapped[str] = mapped_column(String(100), index=True)  # e.g., "management.ssh.version"
    operator: Mapped[str] = mapped_column(String(20))  # eq, gte, lte, in, not_in, contains, regex
    expected_value: Mapped[str] = mapped_column(String(255))  # JSON-encoded expected value or string
    severity: Mapped[str] = mapped_column(String(20))  # LOW, MEDIUM, HIGH, CRITICAL
    reference_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    remediation_template: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    findings: Mapped[List["Finding"]] = relationship("Finding", back_populates="rule")  # type: ignore # noqa: F821
