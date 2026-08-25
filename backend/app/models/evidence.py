"""
SQLAlchemy model for Tamper-Evident Hash Chain Audit Evidence Records.
"""

from datetime import datetime, timezone
import uuid
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class EvidenceRecord(Base):
    __tablename__ = "evidence_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    audit_id: Mapped[str] = mapped_column(String(36), ForeignKey("audits.id"), index=True)
    sequence_num: Mapped[int] = mapped_column(Integer, index=True)  # 1, 2, 3...
    stage: Mapped[str] = mapped_column(String(50))  # INGESTION, PARSE, NORMALIZE, COMPLIANCE, VERIFY, REMEDIATION, APPROVAL
    evidence_ref: Mapped[str] = mapped_column(String(50))  # e.g., EV-101
    
    # Hash Chain Fields
    previous_hash: Mapped[str] = mapped_column(String(64))
    record_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    
    # Payload metadata
    payload_summary: Mapped[dict] = mapped_column(JSON)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    audit: Mapped["Audit"] = relationship("Audit", back_populates="evidence_records")  # type: ignore # noqa: F821
