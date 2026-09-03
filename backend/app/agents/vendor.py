"""
Vendor Identification Agent.
Performs deterministic hardware, vendor, and operating system identification with confidence scoring.
"""

from typing import Optional
from pydantic import BaseModel, Field
import re

from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.parsers.cisco_parser import CiscoParser
from app.parsers.juniper_parser import JuniperParser


class VendorIdentificationInput(BaseModel):
    """Input payload for VendorIdentificationAgent."""
    content: str = Field(description="Configuration content (raw or sanitized)")
    filename: Optional[str] = "config.cfg"


class VendorIdentificationOutput(BaseModel):
    """Structured vendor identification result."""
    vendor: str
    platform: str
    device_type: str = "router"
    confidence: float
    method: str  # "deterministic" | "deterministic+fallback"
    matched_parser: str


class VendorIdentificationAgent(BaseAgent):
    """
    VendorIdentificationAgent inspects configuration directives to determine
    the exact hardware vendor and OS platform using deterministic heuristics.
    """

    name: str = "VendorIdentificationAgent"
    version: str = "1.0.0"
    role: str = "Vendor & OS Platform Identification"
    description: str = "Deterministic detection of Cisco, Juniper, and proprietary/unknown network configurations."
    input_schema = VendorIdentificationInput
    output_schema = VendorIdentificationOutput

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.cisco_parser = CiscoParser()
        self.juniper_parser = JuniperParser()

    async def run(
        self,
        input_data: VendorIdentificationInput,
        audit_id: Optional[str] = None
    ) -> AgentResult:
        content = input_data.content

        # 1. Evaluate Cisco score
        cisco_score = self.cisco_parser.can_parse(content)

        # 2. Evaluate Juniper score
        juniper_score = self.juniper_parser.can_parse(content)

        # 3. Check for specific proprietary/unknown vendor markers
        unknown_vendor_match = re.search(r'vendor-type\s+"([^"]+)"', content, re.IGNORECASE)
        has_unknown_syntax = "set xyz-timeout" in content or "remote-console-protocol" in content

        self.record_tool_call(
            tool_name="evaluate_syntax_scores",
            arguments={"cisco_score": cisco_score, "juniper_score": juniper_score},
            result_summary=f"Evaluated scores: Cisco={cisco_score}, Juniper={juniper_score}"
        )

        # Decision thresholding
        if cisco_score >= 0.4 and cisco_score > juniper_score:
            output = VendorIdentificationOutput(
                vendor="Cisco",
                platform="IOS",
                device_type="router",
                confidence=min(cisco_score, 0.99),
                method="deterministic",
                matched_parser="CiscoParser"
            )
            evidence_ref = "EV-VEND-CISCO"
            self.add_evidence(evidence_ref)
            
            return AgentResult(
                agent_name=self.name,
                status="completed",
                confidence=output.confidence,
                decision_summary=f"Deterministically identified Cisco IOS configuration (confidence: {output.confidence * 100:.0f}%).",
                data=output.model_dump(),
                evidence_refs=[evidence_ref]
            )

        elif juniper_score >= 0.4:
            output = VendorIdentificationOutput(
                vendor="Juniper",
                platform="Junos",
                device_type="firewall",
                confidence=min(juniper_score, 0.99),
                method="deterministic",
                matched_parser="JuniperParser"
            )
            evidence_ref = "EV-VEND-JUNIPER"
            self.add_evidence(evidence_ref)

            return AgentResult(
                agent_name=self.name,
                status="completed",
                confidence=output.confidence,
                decision_summary=f"Deterministically identified Juniper Junos configuration (confidence: {output.confidence * 100:.0f}%).",
                data=output.model_dump(),
                evidence_refs=[evidence_ref]
            )

        else:
            # Unknown / Proprietary Fallback
            if unknown_vendor_match:
                vendor_name = unknown_vendor_match.group(1)
            elif (input_data.filename and ("vendorx" in input_data.filename.lower() or "vendor-x" in input_data.filename.lower())) or "vendor-x" in content.lower() or "vendorx" in content.lower() or "vx-" in content.lower() or "xyz-timeout" in content.lower():
                vendor_name = "Vendor-X"
            else:
                vendor_name = "UNKNOWN"

            output = VendorIdentificationOutput(
                vendor=vendor_name,
                platform="ProprietaryNOS" if has_unknown_syntax or vendor_name == "Vendor-X" else "UNKNOWN",
                device_type="switch" if "switch" in content.lower() else "router",
                confidence=0.42,
                method="deterministic+fallback",
                matched_parser="GenericParser"
            )
            evidence_ref = "EV-VEND-UNKNOWN"
            self.add_evidence(evidence_ref)

            return AgentResult(
                agent_name=self.name,
                status="completed",
                confidence=0.42,
                decision_summary=(
                    f"Configuration does not match standard Cisco/Juniper syntax. "
                    f"Flagged as {vendor_name} for GenericParser and adaptive learning."
                ),
                data=output.model_dump(),
                evidence_refs=[evidence_ref]
            )
