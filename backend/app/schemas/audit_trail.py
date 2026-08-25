"""
Tamper-Evident Cryptographic Hash-Chain Schemas.
Implements the immutable audit trail and blockchain-inspired verification models.
"""

from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
import uuid
from pydantic import BaseModel, Field


class AuditTrailBlock(BaseModel):
    """Immutable cryptographic block representing a verified agent execution stage."""
    id: str = Field(default_factory=lambda: f"blk-{uuid.uuid4().hex[:12]}")
    audit_id: str
    sequence_number: int = Field(ge=1, description="1-indexed monotonic block sequence number")
    event_type: str = Field(description="Audit event identifier, e.g. 'AUDIT_CREATED', 'COMPLIANCE_EVALUATED', 'REMEDIATION_CREATED'")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    agent_name: str = Field(description="Executing Agent Class Name, e.g. 'ComplianceAgent'")
    agent_version: str = Field(default="v1.0.0", description="Semantic version of agent, e.g. 'v1.0.0'")
    payload_hash: str = Field(description="SHA-256 canonical hash of the stage event payload")
    previous_hash: str = Field(description="Cryptographic block hash of previous block or GENESIS")
    block_hash: str = Field(description="SHA-256(previous_hash + payload_hash + timestamp + agent_name + agent_version)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Summary event metadata and evidence references")
    signature_status: str = Field(default="VALID", description="'VALID' | 'UNSIGNED' | 'INVALID'")


class ChainVerificationResponse(BaseModel):
    """Integrity verification response confirming zero tampering across the audit ledger."""
    audit_id: str
    valid: bool = Field(description="True if all cryptographic hashes chain consecutively from genesis with zero tampering")
    blocks_checked: int
    first_invalid_block: Optional[int] = Field(default=None, description="Block sequence number where tampering occurred, or null if valid")
    errors: List[str] = Field(default_factory=list, description="Descriptive list of cryptographic failure reasons")
    verification_timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    genesis_hash: Optional[str] = None
    latest_hash: Optional[str] = None
    blocks: List[AuditTrailBlock] = Field(default_factory=list)
