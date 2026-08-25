"""
Executive & Technical Reporting Agent.
Generates CISO-ready executive summaries, comprehensive technical audit documentation,
CSV findings matrices, and canonical JSON archives.
"""

import io
import csv
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone

from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.schemas.reporting import (
    ReportInput,
    ReportOutput,
    ExecutiveReport,
    TechnicalReport,
)
from app.core.events import event_bus


class ReportingAgent(BaseAgent):
    """
    ReportingAgent synthesizes multi-tier compliance deliverables for executives and SecOps engineers.
    """

    name: str = "ReportingAgent"
    version: str = "1.0.0"
    role: str = "Executive Compliance Reporter & Documentation Synthesizer"
    description: str = "Compiles CISO executive summaries, technical audit logs with line evidence, and CSV/JSON export artifacts."
    input_schema = ReportInput
    output_schema = ReportOutput

    def _generate_executive_summary(self, input_data: ReportInput) -> ExecutiveReport:
        score = input_data.compliance_score_pct
        failed = input_data.failed_rules_count
        vendor = input_data.vendor
        filename = input_data.filename
        audit_id = input_data.audit_id

        posture = "NON-COMPLIANT (CRITICAL)" if score < 60 else ("COMPLIANT" if score >= 85 else "PARTIALLY COMPLIANT")

        markdown = f"""# Executive Compliance & Cybersecurity Briefing
**Target Device**: `{filename}` ({vendor})  
**Audit Identifier**: `{audit_id}`  
**Evaluation Date**: `{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}`  
**Overall Posture**: **{posture}** (Score: **{score:.1f}%**)

---

### Executive Overview
SentinelX completed an autonomous, tamper-evident security audit of `{filename}` against official **CIS Benchmark & NIST SP 800-53** security controls. 

- **Total Controls Evaluated**: {input_data.total_rules_evaluated}
- **Compliant Controls**: {input_data.passed_rules_count}
- **Non-Compliant Findings**: {failed} (Highest Contextual Risk: {input_data.highest_risk_score}/10)

### Key Vulnerability Highlights
"""
        risk_drivers = []
        for fnd in input_data.findings[:3]:
            markdown += f"- **[{fnd.get('severity', 'HIGH')}] {fnd.get('rule_id')}**: {fnd.get('title')} (Current: `{fnd.get('current_value')}`, Target: `{fnd.get('expected_value')}`)\n"
            risk_drivers.append(f"{fnd.get('rule_id')}: {fnd.get('title')}")

        markdown += """
### Strategic SecOps Action Plan
1. **Immediate Execution**: Apply authorized vendor remediation playbooks to disable legacy management protocols (Telnet) and enforce SSH v2.
2. **Audit Verification**: Verify zero transit traffic impact using the automated rollback verification runbook.
3. **Continuous Governance**: Retain cryptographic hash-chain evidence in the immutable compliance ledger.
"""

        recs = [
            "Apply zero-risk reversible CLI playbook on target router.",
            "Verify centralized syslog forwarding on UDP 514.",
            "Enforce AAA new-model authentication with local fallback credentials."
        ]

        return ExecutiveReport(
            audit_id=audit_id,
            title=f"SentinelX Executive Security Audit — {vendor} ({filename})",
            target_device=f"{vendor} ({filename})",
            compliance_score_pct=score,
            posture_status=posture,
            executive_summary_markdown=markdown,
            key_risk_drivers=risk_drivers,
            strategic_recommendations=recs,
        )

    def _generate_technical_report(self, input_data: ReportInput) -> TechnicalReport:
        audit_id = input_data.audit_id
        vendor = input_data.vendor
        findings = input_data.findings

        # 1. Technical Markdown
        tech_md = f"""# SentinelX Technical Compliance & Evidence Audit Report
**Audit ID**: `{audit_id}`  
**Target Hardware**: `{vendor}` (`{input_data.filename}`)  
**Deterministic Compliance Score**: `{input_data.compliance_score_pct:.1f}%`

---

## Detailed Findings & Line-Level Audit Evidence
"""
        for fnd in findings:
            tech_md += f"""### [{fnd.get('severity', 'HIGH')}] {fnd.get('rule_id')}: {fnd.get('title')}
- **Field Path**: `{fnd.get('field_path')}`
- **Source Line**: `{fnd.get('source_file')}:{fnd.get('line_start')}`
- **Current Configuration**: `{fnd.get('current_value')}`
- **Expected Compliance Constraint**: `{fnd.get('expected_value')}`
- **Evidence Reference**: `{fnd.get('evidence_ref', 'EV-COMP')}`
- **Remediation Directive**: `{fnd.get('remediation_template', 'N/A')}`

```text
{fnd.get('raw_evidence', 'N/A')}
```
---
"""

        # 2. CSV Generation
        csv_output = io.StringIO()
        writer = csv.writer(csv_output)
        writer.writerow([
            "Audit_ID",
            "Rule_ID",
            "Severity",
            "Title",
            "Current_Value",
            "Expected_Value",
            "Source_File",
            "Line_Start",
            "Evidence_Ref",
            "Remediation",
        ])
        for fnd in findings:
            writer.writerow([
                audit_id,
                fnd.get("rule_id", ""),
                fnd.get("severity", ""),
                fnd.get("title", ""),
                str(fnd.get("current_value", "")),
                str(fnd.get("expected_value", "")),
                fnd.get("source_file", ""),
                str(fnd.get("line_start", "")),
                fnd.get("evidence_ref", ""),
                fnd.get("remediation_template", ""),
            ])

        # 3. Canonical JSON structure
        json_dict = {
            "audit_id": audit_id,
            "vendor": vendor,
            "filename": input_data.filename,
            "compliance_score_pct": input_data.compliance_score_pct,
            "total_rules": input_data.total_rules_evaluated,
            "passed_rules": input_data.passed_rules_count,
            "failed_rules": input_data.failed_rules_count,
            "findings": findings,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

        return TechnicalReport(
            audit_id=audit_id,
            technical_report_markdown=tech_md,
            csv_export_content=csv_output.getvalue(),
            json_export_dict=json_dict,
        )

    async def run(
        self,
        input_data: ReportInput,
        audit_id: Optional[str] = None
    ) -> AgentResult:
        audit_id = audit_id or input_data.audit_id

        exec_report = self._generate_executive_summary(input_data)
        tech_report = self._generate_technical_report(input_data)

        self.record_tool_call(
            tool_name="synthesize_compliance_deliverables",
            arguments={"audit_id": audit_id, "score": input_data.compliance_score_pct},
            result_summary="Generated Executive Summary, Technical Report, CSV Matrix, and JSON Archive."
        )

        evidence_ref = f"EV-REP-{audit_id}"
        self.add_evidence(evidence_ref)

        output_data = ReportOutput(
            audit_id=audit_id,
            executive_report=exec_report,
            technical_report=tech_report,
        )

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=1.0,
            decision_summary=(
                f"Generated CISO Executive Summary and Technical Audit Deliverables for {input_data.vendor}. "
                f"Overall Score: {input_data.compliance_score_pct}%. Export artifacts ready in CSV, JSON, and Markdown."
            ),
            data=output_data.model_dump(),
            evidence_refs=[evidence_ref],
        )


reporting_agent = ReportingAgent()
