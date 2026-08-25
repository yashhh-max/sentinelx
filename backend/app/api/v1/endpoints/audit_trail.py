"""
Tamper-Evident Audit Trail & Cryptographic Hash-Chain Verification API Endpoints.
"""

from typing import List
from fastapi import APIRouter, HTTPException
from app.services.audit_trail_service import audit_trail_service
from app.schemas.audit_trail import ChainVerificationResponse, AuditTrailBlock

router = APIRouter()


@router.get("/{audit_id}/verify-chain", response_model=ChainVerificationResponse)
async def verify_audit_hash_chain(audit_id: str):
    """
    Verify the consecutive SHA-256 cryptographic hash-chain across all agent execution stages.
    Proves zero post-audit tampering in accordance with blockchain security standards.
    """
    return audit_trail_service.verify_chain(audit_id)


@router.get("/{audit_id}/trail", response_model=List[AuditTrailBlock])
async def get_audit_trail(audit_id: str):
    """
    Retrieve the complete chronologically ordered cryptographic block trail for an audit.
    """
    return audit_trail_service.get_trail(audit_id)
