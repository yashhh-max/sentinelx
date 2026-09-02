"""
SQLAlchemy models for SentinelX Copilot: Sessions, Messages, and Tool Invocations.
"""

from datetime import datetime, timezone
import uuid
from typing import List, Optional
from sqlalchemy import String, Text, DateTime, ForeignKey, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class CopilotSession(Base):
    __tablename__ = "copilot_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    user_id: Mapped[str] = mapped_column(String(100), default="secops-admin")
    user_role: Mapped[str] = mapped_column(String(50), default="SECURITY_ADMIN")
    
    # Active scoped entity references (conversation memory pointers)
    context_audit_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    context_finding_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    context_device_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    messages: Mapped[List["CopilotMessage"]] = relationship("CopilotMessage", back_populates="session", cascade="all, delete-orphan")


class CopilotMessage(Base):
    __tablename__ = "copilot_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    session_id: Mapped[str] = mapped_column(String(36), ForeignKey("copilot_sessions.id"), index=True)
    role: Mapped[str] = mapped_column(String(20))  # user, copilot, system
    content: Mapped[str] = mapped_column(Text)
    
    # Evidence & Telemetry metadata
    confidence: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)  # HIGH, MEDIUM, LOW, INSUFFICIENT_EVIDENCE
    intent: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    citations: Mapped[Optional[dict]] = mapped_column(JSON, default=list)
    tools_used: Mapped[Optional[dict]] = mapped_column(JSON, default=list)
    actions: Mapped[Optional[dict]] = mapped_column(JSON, default=list)
    provider_used: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    session: Mapped[CopilotSession] = relationship("CopilotSession", back_populates="messages")
    tool_calls: Mapped[List["CopilotToolCall"]] = relationship("CopilotToolCall", back_populates="message", cascade="all, delete-orphan")


class CopilotToolCall(Base):
    __tablename__ = "copilot_tool_calls"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    message_id: Mapped[str] = mapped_column(String(36), ForeignKey("copilot_messages.id"), index=True)
    tool_name: Mapped[str] = mapped_column(String(100), index=True)
    arguments: Mapped[dict] = mapped_column(JSON, default=dict)
    result_summary: Mapped[str] = mapped_column(Text)
    duration_ms: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(30), default="SUCCESS")  # SUCCESS, FAILED, DENIED
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    message: Mapped[CopilotMessage] = relationship("CopilotMessage", back_populates="tool_calls")
