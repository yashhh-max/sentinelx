"""
SQLAlchemy model for Adaptive Knowledge / Learned Configuration Mappings.
Implements the core differentiator: "Teach Once. Audit Forever."
"""

from datetime import datetime, timezone
import uuid
from typing import Optional
from sqlalchemy import String, Text, DateTime, ForeignKey, Float, Integer, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class LearnedMapping(Base):
    __tablename__ = "learned_mappings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    vendor_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("vendors.id"), nullable=True)
    vendor_name: Mapped[str] = mapped_column(String(100), index=True)  # e.g., "Vendor-X"
    raw_syntax_pattern: Mapped[str] = mapped_column(String(255), index=True)  # e.g., "set xyz-timeout {val}"
    raw_command_example: Mapped[str] = mapped_column(String(255))  # e.g., "set xyz-timeout 900"
    
    # Target Normalized Schema Path
    target_field: Mapped[str] = mapped_column(String(100), index=True)  # e.g., "management.session_timeout"
    value_type: Mapped[str] = mapped_column(String(50), default="integer")  # integer, string, boolean, list
    value_unit: Mapped[Optional[str]] = mapped_column(String(30), default="seconds")
    
    # Metadata & Provenance
    context_domain: Mapped[str] = mapped_column(String(100), default="management")  # management, remote_access, logging
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    created_by: Mapped[str] = mapped_column(String(100), default="administrator")
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    vendor: Mapped[Optional["Vendor"]] = relationship("Vendor", back_populates="learned_mappings")  # type: ignore # noqa: F821
