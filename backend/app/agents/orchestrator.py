"""
Master Audit Orchestrator Agent.
Coordinates multi-agent execution planning, dynamic task delegation, state machine transitions, and telemetry.
"""

import time
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
import uuid

from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.schemas.orchestrator import (
    OrchestratorInput,
    OrchestratorOutput,
    AuditPlan,
    AuditPlanStep,
)
from app.agents.ingestion import IngestionAgent
from app.agents.vendor import VendorIdentificationAgent
from app.agents.normalization import NormalizationAgent
from app.agents.compliance import ComplianceAgent
from app.agents.risk import RiskAgent
from app.agents.verifier import AdversarialVerifierAgent
from app.parsers.cisco_parser import CiscoParser
from app.parsers.juniper_parser import JuniperParser
from app.parsers.generic_parser import GenericParser
from app.core.events import event_bus


class OrchestratorAgent(BaseAgent):
    """
    OrchestratorAgent is the master state machine that plans, dispatches, and monitors
    the multi-agent audit lifecycle across all 7 stages.
    """

    name: str = "OrchestratorAgent"
    version: str = "1.0.0"
    role: str = "Master Audit Orchestrator & State Machine"
    description: str = "Creates dynamic audit execution plans, delegates tasks across autonomous agents, and manages audit state."
    input_schema = OrchestratorInput
    output_schema = OrchestratorOutput

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.ingestion_agent = IngestionAgent(provider=self.provider)
        self.vendor_agent = VendorIdentificationAgent(provider=self.provider)
        self.normalization_agent = NormalizationAgent(provider=self.provider)
        self.compliance_agent = ComplianceAgent(provider=self.provider)
        self.risk_agent = RiskAgent(provider=self.provider)
        self.verifier_agent = AdversarialVerifierAgent(provider=self.provider)
        self.cisco_parser = CiscoParser()
        self.juniper_parser = JuniperParser()
        self.generic_parser = GenericParser()

    async def create_audit_plan(self, input_data: OrchestratorInput, audit_id: str) -> AuditPlan:
        """
        Synthesizes a structured multi-step execution plan tailored to the device criticality.
        """
        plan_steps = [
            AuditPlanStep(
                step_number=1,
                step_id="ingestion",
                agent_name="IngestionAgent",
                purpose="Validate file integrity, calculate SHA-256 hash, and sanitize credentials",
                dependencies=[],
                status="pending"
            ),
            AuditPlanStep(
                step_number=2,
                step_id="vendor_id",
                agent_name="VendorIdentificationAgent",
                purpose="Identify hardware vendor, device family, and operating system dialect",
                dependencies=["ingestion"],
                status="pending"
            ),
            AuditPlanStep(
                step_number=3,
                step_id="ast_parsing",
                agent_name="ConfigParser",
                purpose="Parse configuration directives into structured AST and line evidence map",
                dependencies=["vendor_id"],
                status="pending"
            ),
            AuditPlanStep(
                step_number=4,
                step_id="normalization",
                agent_name="NormalizationAgent",
                purpose="Normalize parameters into standard vendor-neutral NormalizedSecurityConfig",
                dependencies=["ast_parsing"],
                status="pending"
            ),
            AuditPlanStep(
                step_number=5,
                step_id="compliance",
                agent_name="ComplianceAgent",
                purpose=f"Deterministically evaluate {input_data.framework} security controls",
                dependencies=["normalization"],
                status="pending"
            ),
            AuditPlanStep(
                step_number=6,
                step_id="risk",
                agent_name="RiskAgent",
                purpose="Compute explainable CVSS-aligned risk scores and asset exposure impact",
                dependencies=["compliance"],
                status="pending"
            ),
            AuditPlanStep(
                step_number=7,
                step_id="verifier",
                agent_name="AdversarialVerifierAgent",
                purpose="Challenge non-compliant findings with counter-hypotheses to eliminate false positives",
                dependencies=["risk"],
                status="pending"
            ),
        ]

        rationale = (
            f"Generated 7-step orchestrated audit plan for {input_data.filename} "
            f"(Criticality: {input_data.device_criticality}, Framework: {input_data.framework}). "
            f"Enforces pre-call credential sanitization, deterministic rule evaluation, and adversarial verification."
        )

        return AuditPlan(
            audit_id=audit_id,
            target_filename=input_data.filename,
            framework=input_data.framework,
            device_criticality=input_data.device_criticality,
            plan_rationale=rationale,
            steps=plan_steps,
        )

    async def run(
        self,
        input_data: OrchestratorInput,
        audit_id: Optional[str] = None
    ) -> AgentResult:
        audit_id = audit_id or input_data.audit_id or f"audit-{uuid.uuid4().hex[:8]}"
        filename = input_data.filename
        content = input_data.content
        framework = input_data.framework

        start_time = time.time()
        aggregated_evidence: List[str] = []

        # --- Phase 1: Create Audit Plan ---
        await event_bus.publish({
            "audit_id": audit_id,
            "node_id": "orchestrator",
            "agent_name": self.name,
            "event_type": "STAGE_STARTED",
            "status": "running",
            "message": f"Orchestrator generating 7-step execution plan for '{filename}'...",
        })

        plan = await self.create_audit_plan(input_data, audit_id)
        self.record_tool_call(
            tool_name="create_audit_plan",
            arguments={"framework": framework, "steps_count": len(plan.steps)},
            result_summary=f"Created {len(plan.steps)}-step execution plan"
        )

        # --- Step 1: Ingestion ---
        plan.steps[0].status = "running"
        ingest_res = await self.ingestion_agent.execute(
            {"filename": filename, "content": content},
            audit_id=audit_id
        )
        plan.steps[0].status = ingest_res.status
        plan.steps[0].duration_ms = ingest_res.duration_ms
        if ingest_res.evidence_refs:
            plan.steps[0].evidence_ref = ingest_res.evidence_refs[0]
            aggregated_evidence.extend(ingest_res.evidence_refs)

        if ingest_res.status == "failed":
            return AgentResult(
                agent_name=self.name,
                status="failed",
                confidence=0.0,
                decision_summary=f"Orchestration aborted at Ingestion: {ingest_res.decision_summary}",
                errors=ingest_res.errors
            )

        # --- Step 2: Vendor Identification ---
        plan.steps[1].status = "running"
        vendor_res = await self.vendor_agent.execute(
            {"content": content, "filename": filename},
            audit_id=audit_id
        )
        plan.steps[1].status = vendor_res.status
        plan.steps[1].duration_ms = vendor_res.duration_ms
        if vendor_res.evidence_refs:
            plan.steps[1].evidence_ref = vendor_res.evidence_refs[0]
            aggregated_evidence.extend(vendor_res.evidence_refs)

        vendor_name = vendor_res.data.get("vendor", "UNKNOWN")
        platform_name = vendor_res.data.get("platform", "UNKNOWN")
        matched_parser = vendor_res.data.get("matched_parser", "GenericParser")

        # --- Step 3: AST Parsing ---
        plan.steps[2].status = "running"
        plan.steps[2].agent_name = matched_parser
        parse_start = time.time()

        if matched_parser == "CiscoParser":
            parsed_obj = self.cisco_parser.parse(content, filename=filename)
        elif matched_parser == "JuniperParser":
            parsed_obj = self.juniper_parser.parse(content, filename=filename)
        else:
            parsed_obj = self.generic_parser.parse(content, filename=filename)

        parse_duration = int((time.time() - parse_start) * 1000)
        plan.steps[2].status = "completed"
        plan.steps[2].duration_ms = parse_duration
        plan.steps[2].evidence_ref = f"EV-PARSE-{vendor_name.upper()}"
        aggregated_evidence.append(plan.steps[2].evidence_ref)

        # --- Step 4: Normalization ---
        plan.steps[3].status = "running"
        norm_res = await self.normalization_agent.execute(
            {"vendor": vendor_name, "parsed_config": parsed_obj.model_dump(), "filename": filename},
            audit_id=audit_id
        )
        plan.steps[3].status = norm_res.status
        plan.steps[3].duration_ms = norm_res.duration_ms
        if norm_res.evidence_refs:
            plan.steps[3].evidence_ref = norm_res.evidence_refs[0]
            aggregated_evidence.extend(norm_res.evidence_refs)

        # --- Step 5: Compliance Evaluation ---
        plan.steps[4].status = "running"
        comp_res = await self.compliance_agent.execute(
            {
                "normalized_config": parsed_obj.model_dump(),
                "framework": framework,
                "audit_id": audit_id,
                "vendor": vendor_name,
                "platform": platform_name
            },
            audit_id=audit_id
        )
        plan.steps[4].status = comp_res.status
        plan.steps[4].duration_ms = comp_res.duration_ms
        if comp_res.evidence_refs:
            aggregated_evidence.extend(comp_res.evidence_refs)

        comp_data = comp_res.data
        compliance_score = comp_data.get("compliance_score_pct", 0.0)
        findings = comp_data.get("findings", [])

        # --- Step 6: Risk Analysis ---
        plan.steps[5].status = "running"
        risk_res = await self.risk_agent.execute(
            {
                "audit_id": audit_id,
                "findings": findings,
                "device_criticality": input_data.device_criticality,
                "environment": input_data.environment,
                "exposure": "INTERNET_FACING"
            },
            audit_id=audit_id
        )
        plan.steps[5].status = risk_res.status
        plan.steps[5].duration_ms = risk_res.duration_ms
        if risk_res.evidence_refs:
            plan.steps[5].evidence_ref = risk_res.evidence_refs[0]
            aggregated_evidence.extend(risk_res.evidence_refs)

        # --- Step 7: Adversarial Verification ---
        plan.steps[6].status = "running"
        verif_res = await self.verifier_agent.execute(
            {
                "audit_id": audit_id,
                "findings": findings,
                "normalized_config": parsed_obj.model_dump(),
                "device_role": "WAN_EDGE_ROUTER"
            },
            audit_id=audit_id
        )
        plan.steps[6].status = verif_res.status
        plan.steps[6].duration_ms = verif_res.duration_ms
        if verif_res.evidence_refs:
            plan.steps[6].evidence_ref = verif_res.evidence_refs[0]
            aggregated_evidence.extend(verif_res.evidence_refs)

        crit_count = comp_data.get("findings_critical", 0)
        high_count = comp_data.get("findings_high", 0)
        med_count = comp_data.get("findings_medium", 0)
        low_count = comp_data.get("findings_low", 0)
        unknown_count = len(parsed_obj.unknown_patterns)

        total_duration = int((time.time() - start_time) * 1000)
        clean_evidence = list(dict.fromkeys(aggregated_evidence))

        output_data = OrchestratorOutput(
            audit_id=audit_id,
            filename=filename,
            vendor=vendor_name,
            platform=platform_name,
            framework=framework,
            execution_status="completed",
            audit_plan=plan,
            total_duration_ms=total_duration,
            compliance_score_pct=compliance_score,
            findings_count=len(findings),
            findings_critical=crit_count,
            findings_high=high_count,
            findings_medium=med_count,
            findings_low=low_count,
            unknown_patterns_count=unknown_count,
            evidence_refs=clean_evidence,
            next_recommended_action=(
                "Review critical non-compliant findings and generate vendor remediation plans."
                if crit_count > 0 else "Audit passed baseline policy requirements."
            )
        )

        await event_bus.publish({
            "audit_id": audit_id,
            "node_id": "orchestrator",
            "agent_name": self.name,
            "event_type": "STAGE_COMPLETED",
            "status": "completed",
            "message": (
                f"7-step orchestrated audit completed in {total_duration}ms. "
                f"Compliance Score: {compliance_score}% ({len(findings)} findings verified)."
            ),
            "payload": {
                "compliance_score_pct": compliance_score,
                "findings_count": len(findings),
                "total_duration_ms": total_duration,
            }
        })

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=1.0,
            decision_summary=(
                f"Orchestrated 7-step compliance audit for {vendor_name} {platform_name} device. "
                f"Compliance Score: {compliance_score}%. Verified {len(findings)} findings "
                f"({crit_count} Critical, {high_count} High)."
            ),
            data=output_data.model_dump(),
            evidence_refs=clean_evidence,
        )
