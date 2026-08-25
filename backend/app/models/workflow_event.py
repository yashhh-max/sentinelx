"""
SQLAlchemy model for persisting time-stamped workflow events for live streaming and execution replay.
"""

from datetime import datetime, timezone
import uuid
from typing import Optional
from sqlalchemy import String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class WorkflowEventModel(Base):
    __tablename__ = "workflow_events"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    audit_id: Mapped[str] = mapped_column(String(36), ForeignKey("audits.id"), index=True)
    agent_name: Mapped[str] = mapped_column(String(100), index=True)
    event_type: Mapped[str] = mapped_column(String(50))  # STAGE_STARTED, STAGE_PROGRESS, STAGE_COMPLETED, FINDING_DISCOVERED, VERIFIER_CHALLENGE, etc.
    node_id: Mapped[str] = mapped_column(String(50))  # Node ID matching the React Flow workflow graph
    status: Mapped[str] = mapped_column(String(50))  # running, completed, failed, waiting_approval
    message: Mapped[str] = mapped_column(Text)
    payload: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    audit: Mapped["Audit"] = relationship("Audit", back_populates="events")  # type: ignore # noqa: F821
