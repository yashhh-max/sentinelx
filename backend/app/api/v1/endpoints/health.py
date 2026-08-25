"""
Health and System Status Endpoints.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.core.config import settings
from app.core.database import get_db
from app.providers.factory import get_llm_provider
from pydantic import BaseModel
from typing import Dict, Any

router = APIRouter()


class HealthCheckResponse(BaseModel):
    status: str
    version: str
    project: str
    environment: str
    demo_mode: bool
    database: str
    llm_provider: str
    provider_health: Dict[str, Any]


@router.get("/health", response_model=HealthCheckResponse)
async def health_check(db: AsyncSession = Depends(get_db)):
    """Comprehensive system health and provider connectivity check."""
    
    # Check DB connectivity
    db_status = "healthy"
    try:
        await db.execute(text("SELECT 1"))
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    # Check LLM Provider
    provider = get_llm_provider()
    provider_health = await provider.health_check()

    overall_status = "healthy" if db_status == "healthy" and (provider_health.is_available or settings.DEMO_MODE) else "degraded"

    return HealthCheckResponse(
        status=overall_status,
        version=settings.VERSION,
        project=settings.PROJECT_NAME,
        environment=settings.ENVIRONMENT,
        demo_mode=settings.DEMO_MODE,
        database=db_status,
        llm_provider=provider.provider_name,
        provider_health=provider_health.model_dump()
    )
