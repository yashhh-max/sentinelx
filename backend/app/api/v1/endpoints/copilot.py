"""
SentinelX Copilot API Endpoints: Chat, History, Status, and Telemetry.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.config import settings
from app.agents.copilot import copilot_agent
from app.models.copilot import CopilotSession, CopilotMessage
from app.copilot.schemas import (
    CopilotChatRequest,
    CopilotChatResponse,
    CopilotSessionHistoryItem,
    CopilotStatusResponse,
)
from app.copilot.router import tool_router
from app.providers.factory import get_llm_provider

router = APIRouter()


@router.post("/chat", response_model=CopilotChatResponse, summary="Ask SentinelX Copilot")
async def copilot_chat(
    request: CopilotChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Natural-language cybersecurity control interface.
    Answers inquiries grounded strictly in deterministic compliance evidence and audit records.
    """
    try:
        response = await copilot_agent.process_chat(db, request)
        return response
    except Exception as e:
        import logging
        logging.getLogger(__name__).error(f"Copilot processing error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Copilot processing error: {str(e)}"
        )


@router.get("/status", response_model=CopilotStatusResponse, summary="Get Copilot Provider & Health Status")
async def copilot_status():
    """Retrieve Copilot runtime provider status, NVIDIA availability, and active tools."""
    provider = get_llm_provider()
    health = await provider.health_check()

    return CopilotStatusResponse(
        status="OPERATIONAL" if health.is_available else "DEGRADED",
        default_provider=settings.LLM_PROVIDER,
        nvidia_available=health.is_available and settings.LLM_PROVIDER == "nvidia",
        local_fallback_available=True,
        model_name=settings.NVIDIA_MODEL if settings.LLM_PROVIDER == "nvidia" else "Deterministic Grounding Engine",
        max_tool_calls_per_turn=10,
        active_tools_count=len(tool_router.get_tool_definitions())
    )


@router.get("/history/{session_id}", response_model=List[CopilotSessionHistoryItem], summary="Get Session Message History")
async def get_session_history(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Retrieve chronologically ordered message history for a Copilot session."""
    stmt = select(CopilotMessage).where(
        CopilotMessage.session_id == session_id
    ).order_by(CopilotMessage.created_at.asc())

    res = await db.execute(stmt)
    messages = res.scalars().all()

    return [
        CopilotSessionHistoryItem(
            id=m.id,
            role=m.role,
            content=m.content,
            confidence=m.confidence,
            intent=m.intent,
            citations=m.citations or [],
            tools_used=m.tools_used or [],
            actions=m.actions or [],
            created_at=m.created_at.isoformat()
        )
        for m in messages
    ]


@router.post("/reset", summary="Reset Copilot Conversation Session")
async def reset_session(
    session_id: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Resets an active Copilot session context or generates a clean session ID."""
    if session_id:
        stmt = select(CopilotSession).where(CopilotSession.id == session_id)
        res = await db.execute(stmt)
        sess = res.scalar_one_or_none()
        if sess:
            sess.context_audit_id = None
            sess.context_finding_id = None
            sess.context_device_id = None
            await db.commit()
            return {"status": "RESET", "session_id": session_id}

    import uuid
    new_id = f"copilot-sess-{uuid.uuid4().hex[:10]}"
    return {"status": "INITIALIZED", "session_id": new_id}


@router.get("/tools", summary="List Registered Copilot Tools")
async def list_tools():
    """Retrieve full allowlist schema of all 22 registered tools."""
    return {
        "total_tools": len(tool_router.get_tool_definitions()),
        "tools": tool_router.get_tool_definitions()
    }
