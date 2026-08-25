"""
Contextual Risk Agent.
Calculates explainable, CVSS-aligned risk scores based on asset criticality, network exposure, and business impact.
"""

from typing import Any, Dict, List, Optional
from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.schemas.risk import RiskInput, RiskOutput, RiskAssessment, RiskFactors


class RiskAgent(BaseAgent):
    """
    RiskAgent evaluates the real-world exploitability and business blast radius of non-compliant findings.
    """

    name: str = "RiskAgent"
    version: str = "1.0.0"
    role: str = "Contextual Risk & Asset Impact Analyzer"
    description: str = "Computes explainable CVSS-aligned risk scores adjusted by device criticality and exposure tier."
    input_schema = RiskInput
    output_schema = RiskOutput

    def _calculate_finding_risk(
        self,
        finding: Dict[str, Any],
        device_criticality: str,
        exposure: str
    ) -> RiskAssessment:
        severity = str(finding.get("severity", "MEDIUM")).upper()
        rule_id = str(finding.get("rule_id", "UNKNOWN"))
        title = str(finding.get("title", "Security Finding"))
        finding_id = str(finding.get("finding_id", "fnd-unknown"))

        # Base CVSS-aligned severity weight
        base_weights = {
            "CRITICAL": 8.5,
            "HIGH": 7.0,
            "MEDIUM": 5.0,
            "LOW": 2.5
        }
        base_score = base_weights.get(severity, 5.0)

        # Exposure multiplier
        exposure_weights = {
            "INTERNET_FACING": 1.15,
            "DMZ": 1.05,
            "INTERNAL": 0.90,
            "MANAGEMENT_ONLY": 0.80
        }
        exp_mult = exposure_weights.get(exposure.upper(), 1.0)

        # Asset criticality multiplier
        crit_weights = {
            "CRITICAL": 1.10,
            "HIGH": 1.00,
            "MEDIUM": 0.85,
            "LOW": 0.70
        }
        crit_mult = crit_weights.get(device_criticality.upper(), 1.0)

        # Likelihood heuristic
        likelihood_map = {
            "CRITICAL": 0.90,
            "HIGH": 0.75,
            "MEDIUM": 0.50,
            "LOW": 0.25
        }
        likelihood = likelihood_map.get(severity, 0.5)

        # Calculate final adjusted score clamped to 10.0
        final_score = min(10.0, round(base_score * exp_mult * crit_mult, 1))

        if final_score >= 8.5:
            risk_level = "CRITICAL"
        elif final_score >= 7.0:
            risk_level = "HIGH"
        elif final_score >= 4.0:
            risk_level = "MEDIUM"
        else:
            risk_level = "LOW"

        justification = (
            f"Base severity ({severity}: {base_score}) scaled by {exposure} exposure multiplier "
            f"({exp_mult}x) and {device_criticality} asset criticality multiplier ({crit_mult}x), "
            f"resulting in an explainable contextual risk score of {final_score}/10."
        )

        factors = RiskFactors(
            base_severity=severity,
            likelihood=likelihood,
            exposure=exposure,
            asset_criticality=device_criticality,
            business_impact=device_criticality,
        )

        return RiskAssessment(
            finding_id=finding_id,
            rule_id=rule_id,
            title=title,
            risk_score=final_score,
            overall_risk_level=risk_level,
            risk_factors=factors,
            explainable_justification=justification,
        )

    async def run(
        self,
        input_data: RiskInput,
        audit_id: Optional[str] = None
    ) -> AgentResult:
        audit_id = audit_id or input_data.audit_id
        findings = input_data.findings
        device_crit = input_data.device_criticality
        exposure = input_data.exposure

        assessments: List[RiskAssessment] = []
        crit_count = 0
        high_count = 0
        med_count = 0
        low_count = 0
        total_score = 0.0

        for fnd in findings:
            assessment = self._calculate_finding_risk(fnd, device_crit, exposure)
            assessments.append(assessment)
            total_score += assessment.risk_score

            if assessment.overall_risk_level == "CRITICAL":
                crit_count += 1
            elif assessment.overall_risk_level == "HIGH":
                high_count += 1
            elif assessment.overall_risk_level == "MEDIUM":
                med_count += 1
            else:
                low_count += 1

        avg_score = round(total_score / len(assessments), 1) if assessments else 0.0
        max_score = max([a.risk_score for a in assessments]) if assessments else 0.0

        if max_score >= 8.5:
            overall_posture = "CRITICAL"
        elif max_score >= 7.0:
            overall_posture = "HIGH"
        elif max_score >= 4.0:
            overall_posture = "MEDIUM"
        else:
            overall_posture = "LOW"

        self.record_tool_call(
            tool_name="calculate_contextual_risk",
            arguments={"findings_count": len(findings), "exposure": exposure, "criticality": device_crit},
            result_summary=f"Evaluated {len(findings)} findings: Max Risk {max_score}/10, Avg Risk {avg_score}/10 ({overall_posture})"
        )

        evidence_ref = f"EV-RISK-{audit_id}"
        self.add_evidence(evidence_ref)

        output_data = RiskOutput(
            audit_id=audit_id,
            highest_risk_score=max_score,
            average_risk_score=avg_score,
            critical_risks_count=crit_count,
            high_risks_count=high_count,
            medium_risks_count=med_count,
            low_risks_count=low_count,
            assessments=assessments,
            overall_posture_risk=overall_posture,
        )

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=1.0,
            decision_summary=(
                f"Completed contextual risk analysis for {len(findings)} findings. "
                f"Device Risk Posture: {overall_posture} (Max Risk: {max_score}/10). "
                f"Identified {crit_count} Critical and {high_count} High asset risks."
            ),
            data=output_data.model_dump(),
            evidence_refs=[evidence_ref],
        )
