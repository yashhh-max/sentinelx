"""
Compliance Orchestration Service.
Coordinates the end-to-end pipeline: Ingestion -> Vendor Identification -> Parsing -> Normalization -> Deterministic Compliance Evaluation.
"""

from typing import Any, Dict, Optional
import logging
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.parser_service import parser_service, ParserService
from app.agents.normalization import NormalizationAgent
from app.agents.compliance import ComplianceAgent
from app.core.events import event_bus

logger = logging.getLogger(__name__)


class ComplianceService:
    """
    Service coordinating configuration normalization and deterministic compliance evaluation.
    """

    def __init__(self):
        self.parser_service = parser_service
        self.normalization_agent = NormalizationAgent()
        self.compliance_agent = ComplianceAgent()

    async def audit_configuration(
        self,
        content: str,
        filename: str = "config.cfg",
        framework: str = "ALL",
        audit_id: Optional[str] = None,
        db: Optional[AsyncSession] = None
    ) -> Dict[str, Any]:
        """
        Execute full Phase 3 pipeline:
        1. Ingest & Parse AST
        2. Normalize to unified schema
        3. Deterministically evaluate compliance rules
        4. Broadcast live events
        """
        audit_id = audit_id or f"audit-{filename.split('.')[0]}"

        # Step 1: Ingestion & Parser Execution
        parse_result = await self.parser_service.ingest_and_parse(
            content=content,
            filename=filename,
            audit_id=audit_id,
            db=db
        )

        vendor = parse_result.get("vendor", "UNKNOWN")
        normalized_data = parse_result.get("normalized_config", {})

        # Step 2: Normalization Stage
        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "normalizer",
                "agent_name": "NormalizationAgent",
                "event_type": "STAGE_STARTED",
                "status": "running",
                "message": f"Normalizing {vendor} syntax into vendor-neutral NormalizedSecurityConfig...",
            })

        norm_res = await self.normalization_agent.execute(
            {"vendor": vendor, "parsed_config": normalized_data, "filename": filename},
            audit_id=audit_id
        )

        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "normalizer",
                "agent_name": "NormalizationAgent",
                "event_type": "STAGE_COMPLETED",
                "status": "completed",
                "message": norm_res.decision_summary,
            })

        # Step 3: Compliance Evaluation Stage
        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "compliance",
                "agent_name": "ComplianceAgent",
                "event_type": "STAGE_STARTED",
                "status": "running",
                "message": f"Evaluating deterministic {framework} compliance rules...",
            })

        comp_res = await self.compliance_agent.execute(
            {
                "normalized_config": normalized_data,
                "framework": framework,
                "audit_id": audit_id,
                "vendor": vendor,
                "platform": parse_result.get("platform", "UNKNOWN")
            },
            audit_id=audit_id
        )
        comp_data = comp_res.data

        if audit_id:
            await event_bus.publish({
                "audit_id": audit_id,
                "node_id": "compliance",
                "agent_name": "ComplianceAgent",
                "event_type": "STAGE_COMPLETED",
                "status": "completed",
                "message": comp_res.decision_summary,
                "payload": {
                    "compliance_score_pct": comp_data.get("compliance_score_pct", 0),
                    "failed_rules_count": comp_data.get("failed_rules_count", 0),
                    "findings_critical": comp_data.get("findings_critical", 0),
                }
            })

        return {
            "audit_id": audit_id,
            "filename": filename,
            "vendor": vendor,
            "platform": parse_result.get("platform", "UNKNOWN"),
            "framework": framework,
            "line_count": parse_result.get("line_count", 0),
            "sha256": parse_result.get("sha256", ""),
            "compliance_score_pct": comp_data.get("compliance_score_pct", 0.0),
            "total_rules_evaluated": comp_data.get("total_rules_evaluated", 0),
            "passed_rules_count": comp_data.get("passed_rules_count", 0),
            "failed_rules_count": comp_data.get("failed_rules_count", 0),
            "not_applicable_rules_count": comp_data.get("not_applicable_rules_count", 0),
            "insufficient_evidence_rules_count": comp_data.get("insufficient_evidence_rules_count", 0),
            "findings_critical": comp_data.get("findings_critical", 0),
            "findings_high": comp_data.get("findings_high", 0),
            "findings_medium": comp_data.get("findings_medium", 0),
            "findings_low": comp_data.get("findings_low", 0),
            "findings": comp_data.get("findings", []),
            "normalized_config": normalized_data,
            "unknown_patterns_count": parse_result.get("unknown_patterns_count", 0),
        }


compliance_service = ComplianceService()
