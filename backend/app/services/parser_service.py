"""
Centralized Parser and Ingestion Orchestration Service.
Orchestrates: Ingestion -> Vendor Identification -> Parser Selection -> AST Parsing -> Line Evidence Mapping.
"""

from typing import Any, Dict, Optional
import logging
from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.ingestion import IngestionAgent, IngestionInput
from app.agents.vendor import VendorIdentificationAgent, VendorIdentificationInput
from app.parsers.cisco_parser import CiscoParser
from app.parsers.juniper_parser import JuniperParser
from app.parsers.generic_parser import GenericParser
from app.schemas.normalized_config import NormalizedSecurityConfig
from app.core.events import event_bus

logger = logging.getLogger(__name__)


class ParserService:
    """
    Service coordinating configuration ingestion, vendor detection, and parser execution.
    """

    def __init__(self):
        self.ingestion_agent = IngestionAgent()
        self.vendor_agent = VendorIdentificationAgent()
        self.cisco_parser = CiscoParser()
        self.juniper_parser = JuniperParser()
        self.generic_parser = GenericParser()

    async def ingest_and_parse(
        self,
        content: str,
        filename: str = "config.cfg",
        audit_id: Optional[str] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """
        Execute full Phase 2 ingestion and parsing pipeline.
        Emits live telemetry events for each stage.
        """
        # --- Stage 1: Ingestion ---
        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "upload",
                "agent_name": "IngestionAgent",
                "event_type": "STAGE_STARTED",
                "status": "running",
                "message": f"Ingesting configuration file '{filename}'...",
            })

        ingest_res = await self.ingestion_agent.execute(
            {"filename": filename, "content": content},
            audit_id=audit_id
        )

        if ingest_res.status == "failed":
            if audit_id:
                await event_bus.publish({
                    "audit_id": audit_id,
                    "node_id": "upload",
                    "agent_name": "IngestionAgent",
                    "event_type": "STAGE_FAILED",
                    "status": "failed",
                    "message": ingest_res.decision_summary,
                })
            raise ValueError(f"Ingestion failed: {ingest_res.decision_summary}")

        ingest_data = ingest_res.data
        audit_file_id = ingest_data.get("audit_file_id", "file-default")
        sha256_hash = ingest_data.get("sha256", "")
        line_count = ingest_data.get("line_count", 0)

        # --- Stage 2: Vendor Identification ---
        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "vendor",
                "agent_name": "VendorIdentificationAgent",
                "event_type": "STAGE_STARTED",
                "status": "running",
                "message": "Analyzing configuration directives for vendor and OS signature...",
            })

        vendor_res = await self.vendor_agent.execute(
            {"content": content, "filename": filename},
            audit_id=audit_id
        )
        vendor_data = vendor_res.data
        vendor_name = vendor_data.get("vendor", "UNKNOWN")
        platform = vendor_data.get("platform", "UNKNOWN")
        matched_parser_name = vendor_data.get("matched_parser", "GenericParser")

        # --- Stage 3: Parser Selection & Execution ---
        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "parser",
                "agent_name": matched_parser_name,
                "event_type": "STAGE_STARTED",
                "status": "running",
                "message": f"Selected {matched_parser_name}. Parsing AST and extracting line-level evidence...",
            })

        if matched_parser_name == "CiscoParser":
            parsed_config = self.cisco_parser.parse(content, filename=filename)
        elif matched_parser_name == "JuniperParser":
            parsed_config = self.juniper_parser.parse(content, filename=filename)
        else:
            parsed_config = self.generic_parser.parse(content, filename=filename)

        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "parser",
                "agent_name": matched_parser_name,
                "event_type": "STAGE_COMPLETED",
                "status": "completed",
                "message": (
                    f"Parsed {line_count} lines. Extracted {len(parsed_config.evidence_map)} security fields. "
                    f"Identified {len(parsed_config.unknown_patterns)} unknown syntax candidates."
                ),
                "payload": {
                    "extracted_fields_count": len(parsed_config.evidence_map),
                    "unknown_patterns_count": len(parsed_config.unknown_patterns)
                }
            })

        return {
            "audit_file_id": audit_file_id,
            "filename": filename,
            "vendor": vendor_name,
            "platform": platform,
            "parser": matched_parser_name,
            "line_count": line_count,
            "sha256": sha256_hash,
            "sanitized": True,
            "status": "parsed",
            "normalized_config": parsed_config.model_dump(),
            "evidence_count": len(parsed_config.evidence_map),
            "unknown_patterns_count": len(parsed_config.unknown_patterns),
        }


parser_service = ParserService()
