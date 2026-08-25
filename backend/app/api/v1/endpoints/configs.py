"""
Configuration Ingestion and Parsed Inspection API Endpoints.
"""

from typing import Any, Dict, List, Optional
import os
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.services.parser_service import parser_service

router = APIRouter()

# In-memory storage for parsed configs in demo mode
_PARSED_CONFIGS_CACHE: Dict[str, Dict[str, Any]] = {}


class SampleConfigMeta(BaseModel):
    id: str
    vendor: str
    filename: str
    device_type: str
    description: str
    synthetic_benchmark: bool = True
    highlight_features: List[str]


class ConfigIngestRequest(BaseModel):
    filename: str = "config.cfg"
    content: str
    audit_id: Optional[str] = "demo-audit"


class ConfigIngestResponse(BaseModel):
    audit_file_id: str
    filename: str
    vendor: str
    platform: str
    parser: str
    line_count: int
    sha256: str
    sanitized: bool
    status: str
    evidence_count: int
    unknown_patterns_count: int
    normalized_config: Optional[Dict[str, Any]] = None


SAMPLE_CONFIGS = [
    SampleConfigMeta(
        id="cisco-ios-router",
        vendor="Cisco",
        filename="synthetic_cisco_ios_router.cfg",
        device_type="Router / Gateway",
        description="Synthetic Cisco IOS configuration with insecure Telnet enabled, legacy SSH v1, and missing AAA.",
        synthetic_benchmark=True,
        highlight_features=["Insecure Telnet", "Legacy SSH v1", "Weak Password Encryption", "Missing Syslog"]
    ),
    SampleConfigMeta(
        id="juniper-srx-firewall",
        vendor="Juniper",
        filename="synthetic_juniper_srx_firewall.cfg",
        device_type="Security Gateway / Firewall",
        description="Synthetic Juniper Junos configuration with secure SSH v2, NTP synchronization, and active syslog.",
        synthetic_benchmark=True,
        highlight_features=["SSH Protocol v2", "NTP Configured", "Syslog Enabled", "Secure Authentication"]
    ),
    SampleConfigMeta(
        id="unknown-vendor-x-switch",
        vendor="Vendor-X (Unknown)",
        filename="synthetic_vendor_x_switch.cfg",
        device_type="Enterprise Core Switch",
        description="Synthetic custom/proprietary switch containing unrecognized command 'set xyz-timeout 900' for human learning loop demo.",
        synthetic_benchmark=True,
        highlight_features=["Unseen Syntax: set xyz-timeout 900", "Custom Remote Access Syntax", "Adaptive Training Trigger"]
    ),
]


@router.get("/samples", response_model=List[SampleConfigMeta])
async def list_sample_configs():
    """List available synthetic benchmark configurations for auditing."""
    return SAMPLE_CONFIGS


@router.get("/samples/{sample_id}/content")
async def get_sample_config_content(sample_id: str):
    """Retrieve raw text content of a synthetic sample benchmark."""
    sample_map = {
        "cisco-ios-router": ("cisco", "synthetic_cisco_ios_router.cfg"),
        "juniper-srx-firewall": ("juniper", "synthetic_juniper_srx_firewall.cfg"),
        "unknown-vendor-x-switch": ("unknown_vendor", "synthetic_vendor_x_switch.cfg"),
    }

    if sample_id not in sample_map:
        raise HTTPException(status_code=404, detail="Sample configuration not found")

    folder, fname = sample_map[sample_id]
    
    # Locate sample file
    # Check both relative path and data folder from workspace
    possible_paths = [
        os.path.join("data", "sample_configs", folder, fname),
        os.path.join("..", "data", "sample_configs", folder, fname),
        os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "data", "sample_configs", folder, fname),
    ]

    for p in possible_paths:
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                content = f.read()
            return {
                "id": sample_id,
                "filename": fname,
                "content": content
            }

    raise HTTPException(status_code=404, detail=f"Configuration file {fname} not found on disk")


@router.post("/ingest", response_model=ConfigIngestResponse)
async def ingest_config_json(
    request: ConfigIngestRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Ingest raw configuration text payload.
    Triggers IngestionAgent, VendorIdentificationAgent, and Parser selection.
    """
    result = await parser_service.ingest_and_parse(
        content=request.content,
        filename=request.filename,
        audit_id=request.audit_id,
        db=db
    )

    # Cache for quick retrieval
    _PARSED_CONFIGS_CACHE[result["audit_file_id"]] = result

    return ConfigIngestResponse(**result)


@router.post("/upload", response_model=ConfigIngestResponse)
async def upload_config_file(
    file: UploadFile = File(...),
    audit_id: Optional[str] = Form("demo-audit"),
    db: AsyncSession = Depends(get_db)
):
    """
    Multipart/form-data configuration file upload endpoint.
    """
    content_bytes = await file.read()
    content_str = content_bytes.decode("utf-8", errors="replace")

    result = await parser_service.ingest_and_parse(
        content=content_str,
        filename=file.filename or "uploaded_config.cfg",
        audit_id=audit_id,
        db=db
    )

    _PARSED_CONFIGS_CACHE[result["audit_file_id"]] = result

    return ConfigIngestResponse(**result)


@router.get("/{audit_file_id}")
async def get_parsed_config(audit_file_id: str):
    """
    Retrieve parsed configuration details, normalized fields, and line evidence map.
    """
    if audit_file_id in _PARSED_CONFIGS_CACHE:
        return _PARSED_CONFIGS_CACHE[audit_file_id]

    raise HTTPException(status_code=404, detail="Parsed configuration record not found")
