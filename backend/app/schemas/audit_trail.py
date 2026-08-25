"""
Tamper-Evident Cryptographic Hash-Chain Schemas.
Implements the immutable audit trail and blockchain-inspired verification models.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field


class AuditTrailBlock(BaseModel):
    """Immutable cryptographic block representing a verified agent execution stage."""
    block_index: int
    audit_id: str
    stage_name: str = Field(description="'ingestion' | 'vendor_id' | 'ast_parsing' | 'normalization' | 'compliance' | 'risk' | 'verifier' | 'remediation'")
    agent_name: str
    stage_payload_hash: str = Field(description="SHA-256 hash of the stage output data")
    previous_block_hash: str = Field(description="Cryptographic link to the preceding block")
    block_hash: str = Field(description="SHA-256(previous_block_hash + stage_payload_hash + timestamp + agent_name)")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    agent_signature: str = Field(description="Cryptographic agent identity tag")


class ChainVerificationResponse(BaseModel):
    """Integrity verification response confirming zero tampering across the audit ledger."""
    audit_id: str
    chain_intact: bool = Field(description="True if all cryptographic hashes chain consecutively from genesis")
    blocks_evaluated: int
    genesis_hash: str
    latest_hash: str
    verification_timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    blocks: List[AuditTrailBlock] = Field(default_factory=list)
    tamper_detected_at_block: Optional[int] = None
