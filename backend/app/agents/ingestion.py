"""
Configuration Ingestion Agent.
Handles configuration ingestion, integrity validation, SHA-256 calculation, and credential sanitization.
"""

from typing import Optional
from pydantic import BaseModel, Field
import uuid

from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.core.security import calculate_sha256, sanitize_config


class IngestionInput(BaseModel):
    """Input payload for configuration ingestion."""
    filename: str = Field(default="config.cfg", description="Original filename")
    content: str = Field(description="Raw text configuration content")
    device_id: Optional[str] = None


class IngestionOutput(BaseModel):
    """Structured output from IngestionAgent."""
    audit_file_id: str
    filename: str
    sha256: str
    line_count: int
    size_bytes: int
    sanitized: bool = True
    redaction_count: int = 0
    status: str = "accepted"


class IngestionAgent(BaseAgent):
    """
    IngestionAgent validates configuration files, calculates SHA-256 hashes,
    and produces sanitized snapshots before any external reasoning occurs.
    """

    name: str = "IngestionAgent"
    version: str = "1.0.0"
    role: str = "Configuration Ingestion & Integrity Validation"
    description: str = "Validates file integrity, calculates SHA-256 hash, counts lines, and generates sanitized snapshot."
    input_schema = IngestionInput
    output_schema = IngestionOutput

    async def run(self, input_data: IngestionInput, audit_id: Optional[str] = None) -> AgentResult:
        content = input_data.content
        filename = input_data.filename

        if not content or not content.strip():
            return AgentResult(
                agent_name=self.name,
                status="failed",
                confidence=0.0,
                decision_summary="Ingestion failed: Configuration content is empty.",
                data={},
                evidence_refs=[],
                errors=["Empty configuration payload"]
            )

        # 1. Calculate SHA-256 hash
        sha256_hash = calculate_sha256(content)
        self.record_tool_call(
            tool_name="calculate_sha256",
            arguments={"length": len(content)},
            result_summary=f"SHA-256 checksum: {sha256_hash[:16]}..."
        )

        # 2. Count lines and compute size
        lines = content.splitlines()
        line_count = len(lines)
        size_bytes = len(content.encode("utf-8"))

        # 3. Sanitize sensitive credentials
        sanitized_content, redaction_count = sanitize_config(content)
        self.record_tool_call(
            tool_name="sanitize_credentials",
            arguments={"redactions": redaction_count},
            result_summary=f"Redacted {redaction_count} sensitive credential patterns"
        )

        # 4. Attach evidence
        evidence_ref = f"EV-ING-{uuid.uuid4().hex[:6].upper()}"
        self.add_evidence(evidence_ref)

        audit_file_id = f"file-{uuid.uuid4()}"

        output_data = IngestionOutput(
            audit_file_id=audit_file_id,
            filename=filename,
            sha256=sha256_hash,
            line_count=line_count,
            size_bytes=size_bytes,
            sanitized=True,
            redaction_count=redaction_count,
            status="accepted"
        )

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=1.0,
            decision_summary=(
                f"Accepted '{filename}' ({line_count} lines, {size_bytes} bytes). "
                f"SHA-256: {sha256_hash[:12]}... Redacted {redaction_count} credentials."
            ),
            data=output_data.model_dump(),
            evidence_refs=[evidence_ref]
        )
