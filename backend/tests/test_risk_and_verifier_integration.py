"""Test full 7-step orchestrated audit with Risk and Adversarial Verifier agents."""

import pytest
import os
from app.agents.orchestrator import OrchestratorAgent


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_full_7_step_orchestrator_pipeline():
    agent = OrchestratorAgent()
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")

    result = await agent.execute(
        {
            "filename": "edge-router.cfg",
            "content": cisco_cfg,
            "framework": "CIS",
            "audit_id": "audit-full-7-step",
            "device_criticality": "CRITICAL"
        },
        audit_id="audit-full-7-step"
    )

    assert result.status == "completed"
    data = result.data
    plan = data["audit_plan"]
    assert len(plan["steps"]) == 7
    assert plan["steps"][5]["step_id"] == "risk"
    assert plan["steps"][5]["status"] == "completed"
    assert plan["steps"][6]["step_id"] == "verifier"
    assert plan["steps"][6]["status"] == "completed"
    assert data["findings_critical"] >= 2
