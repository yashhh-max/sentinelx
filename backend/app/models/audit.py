"""
SQLAlchemy models for Audits, Devices, Vendors, and Ingested Configuration Files.
"""

from datetime import datetime, timezone
import uuid
from typing import List, Optional
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, Float, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class Vendor(Base):
    __tablename__ = "vendors"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    os_family: Mapped[str] = mapped_column(String(100))
    is_known: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    devices: Mapped[List["Device"]] = relationship("Device", back_populates="vendor")
    learned_mappings: Mapped[List["LearnedMapping"]] = relationship("LearnedMapping", back_populates="vendor")  # type: ignore # noqa: F821


class Device(Base):
    __tablename__ = "devices"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    hostname: Mapped[str] = mapped_column(String(255), index=True)
    ip_address: Mapped[Optional[str]] = mapped_column(String(45), nullable=True)
    vendor_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("vendors.id"), nullable=True)
    device_type: Mapped[str] = mapped_column(String(50), default="router")  # router, switch, firewall
    os_version: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    criticality: Mapped[str] = mapped_column(String(20), default="HIGH")  # LOW, MEDIUM, HIGH, CRITICAL
    environment: Mapped[str] = mapped_column(String(50), default="production")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    vendor: Mapped[Optional[Vendor]] = relationship("Vendor", back_populates="devices")
    audits: Mapped[List["Audit"]] = relationship("Audit", back_populates="device")


class Audit(Base):
    __tablename__ = "audits"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    title: Mapped[str] = mapped_column(String(255))
    device_id: Mapped[Optional[str]] = mapped_column(String(36), ForeignKey("devices.id"), nullable=True, index=True)
    status: Mapped[str] = mapped_column(String(50), default="PENDING", index=True)  # PENDING, RUNNING, COMPLETED, FAILED, WAITING_APPROVAL
    framework: Mapped[str] = mapped_column(String(50), default="CIS", index=True)  # CIS, NIST, ALL
    compliance_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    findings_count_critical: Mapped[int] = mapped_column(Integer, default=0)
    findings_count_high: Mapped[int] = mapped_column(Integer, default=0)
    findings_count_medium: Mapped[int] = mapped_column(Integer, default=0)
    findings_count_low: Mapped[int] = mapped_column(Integer, default=0)
    config_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    device: Mapped[Optional[Device]] = relationship("Device", back_populates="audits")
    files: Mapped[List["AuditFile"]] = relationship("AuditFile", back_populates="audit", cascade="all, delete-orphan")
    agent_runs: Mapped[List["AgentRun"]] = relationship("AgentRun", back_populates="audit", cascade="all, delete-orphan")  # type: ignore # noqa: F821
    events: Mapped[List["WorkflowEventModel"]] = relationship("WorkflowEventModel", back_populates="audit", cascade="all, delete-orphan")  # type: ignore # noqa: F821
    findings: Mapped[List["Finding"]] = relationship("Finding", back_populates="audit", cascade="all, delete-orphan")  # type: ignore # noqa: F821
    evidence_records: Mapped[List["EvidenceRecord"]] = relationship("EvidenceRecord", back_populates="audit", cascade="all, delete-orphan")  # type: ignore # noqa: F821


class AuditFile(Base):
    __tablename__ = "audit_files"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    audit_id: Mapped[str] = mapped_column(String(36), ForeignKey("audits.id"), index=True)
    filename: Mapped[str] = mapped_column(String(255))
    raw_content: Mapped[str] = mapped_column(Text)
    sanitized_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    file_hash: Mapped[str] = mapped_column(String(64))
    line_count: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    audit: Mapped[Audit] = relationship("Audit", back_populates="files")
