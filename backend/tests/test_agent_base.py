"""Test BaseAgent contract enforcement, execution lifecycle, and registry."""

import pytest
from typing import Optional
from pydantic import BaseModel, Field
from app.agents.base import BaseAgent
from app.agents.registry import AgentRegistry
from app.schemas.agent import AgentResult
from app.providers.local import LocalProvider


class SampleInputSchema(BaseModel):
    hostname: str
    port: int = Field(default=22, ge=1, le=65535)


class SampleOutputSchema(BaseModel):
    is_secure: bool
    details: str


class MockInspectionAgent(BaseAgent):
    name: str = "MockInspectionAgent"
    version: str = "1.0.0"
    role: str = "Test Inspector"
    description: str = "Mock agent for testing lifecycle and contract"
    input_schema = SampleInputSchema
    output_schema = SampleOutputSchema

    async def run(self, input_data: SampleInputSchema, audit_id: Optional[str] = None) -> AgentResult:
        # Record a tool call
        self.record_tool_call(
            tool_name="port_scan_check",
            arguments={"port": input_data.port},
            result_summary="Port evaluated"
        )
        self.add_evidence("EV-TEST-001")

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=0.98,
            decision_summary=f"Evaluated security on {input_data.hostname}:{input_data.port}",
            data={"is_secure": input_data.port == 22, "details": "Standard SSH port verified"},
            evidence_refs=["EV-TEST-001"]
        )


@pytest.mark.asyncio
async def test_agent_successful_execution():
    provider = LocalProvider()
    agent = MockInspectionAgent(provider=provider)

    result = await agent.execute({"hostname": "router-01", "port": 22}, audit_id="test-audit-1")
    assert result.agent_name == "MockInspectionAgent"
    assert result.status == "completed"
    assert result.confidence == 0.98
    assert result.duration_ms >= 0
    assert "EV-TEST-001" in result.evidence_refs
    assert len(result.tool_calls) == 1
    assert result.tool_calls[0].tool_name == "port_scan_check"


@pytest.mark.asyncio
async def test_agent_input_validation_failure():
    provider = LocalProvider()
    agent = MockInspectionAgent(provider=provider)

    # Missing required 'hostname' and invalid 'port'
    result = await agent.execute({"port": 999999}, audit_id="test-audit-2")
    assert result.status == "failed"
    assert result.confidence == 0.0
    assert len(result.errors) > 0
    assert "Input validation error" in result.decision_summary


def test_agent_registry():
    registry = AgentRegistry()
    registry.register(MockInspectionAgent)

    retrieved_cls = registry.get_agent_class("MockInspectionAgent")
    assert retrieved_cls == MockInspectionAgent

    instance = registry.get_agent("MockInspectionAgent")
    assert isinstance(instance, MockInspectionAgent)

    meta_list = registry.list_agents()
    assert len(meta_list) == 1
    assert meta_list[0].name == "MockInspectionAgent"
    assert meta_list[0].input_schema_name == "SampleInputSchema"
