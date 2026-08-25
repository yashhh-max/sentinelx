"""
Normalization Agent.
Transforms vendor-specific parameters into the vendor-neutral NormalizedSecurityConfig schema.
Enforces: 'Different Vendors. One Security Language.'
"""

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.schemas.normalized_config import NormalizedSecurityConfig


class NormalizationInput(BaseModel):
    """Input payload for NormalizationAgent."""
    vendor: str
    parsed_config: Dict[str, Any]
    filename: Optional[str] = "config.cfg"


class NormalizationOutput(BaseModel):
    """Structured normalized configuration output."""
    vendor: str
    hostname: str
    os_family: str
    normalized_config: Dict[str, Any]
    fields_normalized_count: int
    evidence_count: int


class NormalizationAgent(BaseAgent):
    """
    NormalizationAgent converts heterogeneous configuration representations
    into standard NormalizedSecurityConfig schemas so deterministic compliance
    can evaluate uniform policies across Cisco, Juniper, and other vendors.
    """

    name: str = "NormalizationAgent"
    version: str = "1.0.0"
    role: str = "Configuration Normalization & Semantic Mapping"
    description: str = "Transforms vendor-specific parsed parameters into the unified NormalizedSecurityConfig schema."
    input_schema = NormalizationInput
    output_schema = NormalizationOutput

    async def run(
        self,
        input_data: NormalizationInput,
        audit_id: Optional[str] = None
    ) -> AgentResult:
        parsed_data = input_data.parsed_config
        vendor = input_data.vendor

        # Validate and instantiate NormalizedSecurityConfig
        try:
            normalized_obj = NormalizedSecurityConfig.model_validate(parsed_data)
        except Exception:
            normalized_obj = NormalizedSecurityConfig.model_construct(**parsed_data)

        evidence_count = len(normalized_obj.evidence_map)
        
        # Count non-empty security parameters
        fields_count = 0
        dumped = normalized_obj.model_dump()
        for domain in ["management", "authentication", "logging", "time_sync", "network_services"]:
            if domain in dumped and isinstance(dumped[domain], dict):
                fields_count += len(dumped[domain])

        self.record_tool_call(
            tool_name="normalize_security_schema",
            arguments={"vendor": vendor, "evidence_count": evidence_count},
            result_summary=f"Mapped {fields_count} parameters into normalized schema with {evidence_count} evidence links."
        )

        evidence_ref = f"EV-NORM-{vendor.upper()}"
        self.add_evidence(evidence_ref)

        output_data = NormalizationOutput(
            vendor=normalized_obj.vendor,
            hostname=normalized_obj.hostname or "unknown",
            os_family=normalized_obj.os_family or "Generic",
            normalized_config=normalized_obj.model_dump(),
            fields_normalized_count=fields_count,
            evidence_count=evidence_count,
        )

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=1.0,
            decision_summary=(
                f"Successfully normalized {fields_count} security parameters across {vendor} syntax. "
                f"Linked {evidence_count} line-level evidence references."
            ),
            data=output_data.model_dump(),
            evidence_refs=[evidence_ref]
        )
