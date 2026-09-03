"""
Compliance Agent.
Coordinates deterministic policy evaluation against CIS Benchmark, NIST SP 800-53, and custom baselines.
CRITICAL: Invokes deterministic rule engines; LLMs are never permitted to invent PASS/FAIL outcomes.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.schemas.normalized_config import NormalizedSecurityConfig
from app.compliance.engine import compliance_engine, ComplianceEngine
from app.compliance.models import FindingRecord, ComplianceAuditSummary
from app.core.events import event_bus


class ComplianceInput(BaseModel):
    """Input payload for ComplianceAgent."""
    normalized_config: Dict[str, Any]
    framework: str = Field(default="ALL", description="'CIS' | 'NIST_SP800_53' | 'ALL'")
    audit_id: Optional[str] = "audit-default"
    vendor: Optional[str] = None
    platform: Optional[str] = None


class ComplianceOutput(BaseModel):
    """Structured compliance evaluation outcome."""
    audit_id: str
    framework: str
    compliance_score_pct: float
    total_rules_evaluated: int
    passed_rules_count: int
    failed_rules_count: int
    not_applicable_rules_count: int = 0
    insufficient_evidence_rules_count: int = 0
    findings_critical: int
    findings_high: int
    findings_medium: int
    findings_low: int
    findings: List[FindingRecord] = Field(default_factory=list)


class ComplianceAgent(BaseAgent):
    """
    ComplianceAgent executes deterministic compliance checks against normalized configurations.
    All evaluations are strictly reproducible, mathematical, and traceable to line evidence.
    """

    name: str = "ComplianceAgent"
    version: str = "1.0.0"
    role: str = "Deterministic Compliance Policy Evaluator"
    description: str = "Evaluates normalized configurations against official CIS and NIST SP 800-53 security baselines."
    input_schema = ComplianceInput
    output_schema = ComplianceOutput

    def __init__(self, engine: Optional[ComplianceEngine] = None, **kwargs):
        super().__init__(**kwargs)
        self.engine = engine or compliance_engine

    async def run(
        self,
        input_data: ComplianceInput,
        audit_id: Optional[str] = None
    ) -> AgentResult:
        audit_id = audit_id or input_data.audit_id or "audit-default"
        raw_config = input_data.normalized_config
        framework = input_data.framework

        # Reconstruct NormalizedSecurityConfig
        try:
            config_obj = NormalizedSecurityConfig.model_validate(raw_config)
        except Exception:
            config_obj = NormalizedSecurityConfig.model_construct(**raw_config)

        vendor_name = input_data.vendor or config_obj.vendor
        platform_name = input_data.platform or config_obj.os_family

        # Execute deterministic rule evaluation
        summary: ComplianceAuditSummary = self.engine.evaluate(
            normalized_config=config_obj,
            framework=framework,
            audit_id=audit_id,
            vendor=vendor_name,
            platform=platform_name,
        )

        self.record_tool_call(
            tool_name="evaluate_compliance_rules",
            arguments={"framework": framework, "total_rules": summary.total_rules_evaluated, "vendor": vendor_name},
            result_summary=(
                f"Evaluated {summary.total_rules_evaluated} controls: "
                f"{summary.passed_rules_count} Passed, {summary.failed_rules_count} Failed, "
                f"{summary.insufficient_evidence_rules_count} Insufficient Evidence, "
                f"{summary.not_applicable_rules_count} Not Applicable. "
                f"Score: {summary.compliance_score_pct}%"
            )
        )

        # Attach evidence references for all failed controls
        for fnd in summary.findings:
            if fnd.evidence_ref:
                self.add_evidence(fnd.evidence_ref)

        output_data = ComplianceOutput(
            audit_id=audit_id,
            framework=framework,
            compliance_score_pct=summary.compliance_score_pct,
            total_rules_evaluated=summary.total_rules_evaluated,
            passed_rules_count=summary.passed_rules_count,
            failed_rules_count=summary.failed_rules_count,
            not_applicable_rules_count=summary.not_applicable_rules_count,
            insufficient_evidence_rules_count=summary.insufficient_evidence_rules_count,
            findings_critical=summary.findings_critical,
            findings_high=summary.findings_high,
            findings_medium=summary.findings_medium,
            findings_low=summary.findings_low,
            findings=summary.findings,
        )

        status_text = "Passed" if summary.failed_rules_count == 0 else f"{summary.failed_rules_count} Non-Compliant Controls Identified"

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=1.0,
            decision_summary=(
                f"Evaluated {summary.total_rules_evaluated} {framework} controls: {status_text}. "
                f"Overall Compliance Score: {summary.compliance_score_pct}% "
                f"({summary.findings_critical} Critical, {summary.findings_high} High, {summary.findings_medium} Medium)."
            ),
            data=output_data.model_dump(),
            evidence_refs=self.evidence_refs,
        )
