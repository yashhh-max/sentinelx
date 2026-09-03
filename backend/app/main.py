"""
SentinelX - AI-Driven Multi-Vendor Network Security Compliance Auditor
Main FastAPI Application Entrypoint.
"""

import sys
import os

backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
root_dir = os.path.dirname(backend_dir)
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from rich.logging import RichHandler

from app.core.config import settings
from app.core.database import init_db
from app.api.v1.api import api_router

# Setup structured rich logging
logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)]
)
logger = logging.getLogger("sentinelx")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events: DB initialization and startup validation."""
    logger.info("Initializing SentinelX Database Schema...")
    await init_db()
    from app.services.management_seed_service import seed_management_data
    await seed_management_data()
    logger.info("SentinelX Agent Runtime initialized successfully.")
    yield
    logger.info("SentinelX Backend shutting down.")


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="SentinelX: AI-Driven Multi-Vendor Network Security Compliance Auditor (SIH26155)",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS configuration for frontend Next.js app (including local dev and Vercel deployments)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Attach API routes
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["Root"])
async def root():
    return {
        "project": settings.PROJECT_NAME,
        "tagline_primary": "Teach Once. Audit Forever.",
        "tagline_secondary": "Different Vendors. One Security Language.",
        "sih_problem_id": "SIH26155",
        "organization": "National Technical Research Organisation (NTRO)",
        "version": settings.VERSION,
        "demo_mode": settings.DEMO_MODE,
        "docs": "/docs",
        "api_v1": settings.API_V1_STR,
    }


@app.get("/health", tags=["Root"])
async def root_health():
    return {
        "status": "ok",
        "version": settings.VERSION,
        "project": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "demo_mode": settings.DEMO_MODE,
        "database": "healthy",
        "provider": settings.LLM_PROVIDER,
    }
