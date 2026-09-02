"""
Conversation Memory & Selective Context Builder for SentinelX Copilot.
Fetches grounded state directly from the database to supply context to the reasoning engine.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
import uuid
import json
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.audit import Audit, Device, Vendor, AuditFile
from app.models.finding import Finding, RemediationPlan
from app.models.copilot import CopilotSession, CopilotMessage, CopilotToolCall
from app.models.learned_mapping import LearnedMapping
from app.copilot.schemas import ScopedContext


class ContextManager:
    """Manages active session context, entity lookup, and selective context assembly."""

    @staticmethod
    async def get_or_create_session(
        db: AsyncSession,
        session_id: Optional[str] = None,
        user_id: str = "secops-admin",
        user_role: str = "SECURITY_ADMIN",
        initial_context: Optional[ScopedContext] = None
    ) -> CopilotSession:
        """Fetch an existing session or initialize a new conversation session."""
        if session_id:
            stmt = select(CopilotSession).where(CopilotSession.id == session_id).options(
                selectinload(CopilotSession.messages).selectinload(CopilotMessage.tool_calls)
            )
            result = await db.execute(stmt)
            session = result.scalar_one_or_none()
            if session:
                # Update scoped context if new pointers were passed
                if initial_context:
                    if initial_context.audit_id:
                        session.context_audit_id = initial_context.audit_id
                    if initial_context.finding_id:
                        session.context_finding_id = initial_context.finding_id
                    if initial_context.device_id:
                        session.context_device_id = initial_context.device_id
                return session

        # Create new session
        new_session = CopilotSession(
            id=session_id or f"copilot-sess-{uuid.uuid4().hex[:10]}",
            user_id=user_id,
            user_role=user_role,
            context_audit_id=initial_context.audit_id if initial_context else None,
            context_finding_id=initial_context.finding_id if initial_context else None,
            context_device_id=initial_context.device_id if initial_context else None,
        )
        db.add(new_session)
        await db.commit()
        await db.refresh(new_session)
        return new_session

    @staticmethod
    async def record_message(
        db: AsyncSession,
        session_id: str,
        role: str,
        content: str,
        confidence: Optional[str] = None,
        intent: Optional[str] = None,
        citations: Optional[List[Dict[str, Any]]] = None,
        tools_used: Optional[List[Dict[str, Any]]] = None,
        actions: Optional[List[Dict[str, Any]]] = None,
        provider_used: str = "nvidia",
        latency_ms: int = 0
    ) -> CopilotMessage:
        """Persist a message and its associated telemetry to the database."""
        msg = CopilotMessage(
            session_id=session_id,
            role=role,
            content=content,
            confidence=confidence,
            intent=intent,
            citations=citations or [],
            tools_used=tools_used or [],
            actions=actions or [],
            provider_used=provider_used,
            latency_ms=latency_ms,
        )
        db.add(msg)
        await db.commit()
        await db.refresh(msg)
        return msg

    @staticmethod
    async def record_tool_call(
        db: AsyncSession,
        message_id: str,
        tool_name: str,
        arguments: Dict[str, Any],
        result_summary: str,
        duration_ms: int = 0,
        status: str = "SUCCESS"
    ) -> CopilotToolCall:
        """Persist an individual tool invocation record."""
        tool_call = CopilotToolCall(
            message_id=message_id,
            tool_name=tool_name,
            arguments=arguments,
            result_summary=result_summary,
            duration_ms=duration_ms,
            status=status,
        )
        db.add(tool_call)
        await db.commit()
        return tool_call

    @staticmethod
    async def build_scoped_entity_context(
        db: AsyncSession,
        audit_id: Optional[str] = None,
        finding_id: Optional[str] = None,
        device_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Builds selective, focused context for active entities without dumping entire tables.
        """
        context_data: Dict[str, Any] = {}

        # 1. Finding Context
        if finding_id:
            stmt = select(Finding).where(Finding.id == finding_id).options(
                selectinload(Finding.rule),
                selectinload(Finding.remediation_plan)
            )
            res = await db.execute(stmt)
            fnd = res.scalar_one_or_none()
            if fnd:
                context_data["active_finding"] = {
                    "finding_id": fnd.id,
                    "rule_id": fnd.rule_id,
                    "rule_title": fnd.rule.title if fnd.rule else "Unknown Rule",
                    "severity": fnd.severity,
                    "status": fnd.status,
                    "field_path": fnd.field_path,
                    "current_value": fnd.current_value,
                    "expected_value": fnd.expected_value,
                    "source_file": fnd.source_file,
                    "line_start": fnd.line_start,
                    "line_end": fnd.line_end,
                    "evidence_ref": fnd.evidence_ref,
                    "verifier_status": fnd.verifier_status,
                    "verifier_confidence": fnd.verifier_confidence,
                    "verifier_reasoning": fnd.verifier_reasoning,
                    "has_remediation": fnd.remediation_plan is not None,
                    "remediation_status": fnd.remediation_plan.approval_status if fnd.remediation_plan else None
                }
                if not audit_id:
                    audit_id = fnd.audit_id

        # 2. Audit Context
        if audit_id:
            stmt = select(Audit).where(Audit.id == audit_id).options(
                selectinload(Audit.device).selectinload(Device.vendor),
                selectinload(Audit.files)
            )
            res = await db.execute(stmt)
            aud = res.scalar_one_or_none()
            if aud:
                context_data["active_audit"] = {
                    "audit_id": aud.id,
                    "title": aud.title,
                    "status": aud.status,
                    "framework": aud.framework,
                    "compliance_score": aud.compliance_score,
                    "findings_count_critical": aud.findings_count_critical,
                    "findings_count_high": aud.findings_count_high,
                    "findings_count_medium": aud.findings_count_medium,
                    "findings_count_low": aud.findings_count_low,
                    "device_hostname": aud.device.hostname if aud.device else None,
                    "vendor": aud.device.vendor.name if aud.device and aud.device.vendor else None,
                    "file_count": len(aud.files),
                    "primary_file": aud.files[0].filename if aud.files else None
                }
                if not device_id and aud.device_id:
                    device_id = aud.device_id

        # 3. Device Context
        if device_id:
            stmt = select(Device).where(Device.id == device_id).options(
                selectinload(Device.vendor)
            )
            res = await db.execute(stmt)
            dev = res.scalar_one_or_none()
            if dev:
                context_data["active_device"] = {
                    "device_id": dev.id,
                    "hostname": dev.hostname,
                    "ip_address": dev.ip_address,
                    "vendor": dev.vendor.name if dev.vendor else "Unknown",
                    "device_type": dev.device_type,
                    "os_version": dev.os_version,
                    "criticality": dev.criticality,
                    "environment": dev.environment
                }

        return context_data
