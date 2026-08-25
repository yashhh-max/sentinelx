"""Test TrainingAgent hypothesis formulation, compilation, and learned memory extraction."""

import pytest
from app.agents.training import TrainingAgent
from app.schemas.normalized_config import NormalizedSecurityConfig


@pytest.mark.asyncio
async def test_training_agent_propose_and_confirm():
    agent = TrainingAgent()

    # 1. Propose hypothesis for unknown command
    proposal = agent.propose_unknown_pattern(
        raw_pattern="set xyz-timeout 900",
        vendor="Vendor-X",
        example_snippet="set xyz-timeout 900"
    )
    assert proposal.candidate_field == "management.session_timeout_seconds"
    assert proposal.candidate_value == 900
    assert proposal.confidence >= 0.80

    # 2. Confirm proposal via human feedback
    result = await agent.execute(
        {
            "proposal_id": proposal.proposal_id,
            "vendor": "Vendor-X",
            "raw_pattern": "set xyz-timeout 900",
            "confirmed_field": "management.session_timeout_seconds",
            "reviewer_name": "Chief Security Architect",
            "notes": "Verified against Vendor-X NOS manual section 4.2"
        },
        audit_id="audit-train-1"
    )

    assert result.status == "completed"
    assert result.confidence == 1.0
    data = result.data
    assert data["target_field"] == "management.session_timeout_seconds"
    assert data["status"] == "ACTIVE"

    # 3. Test applying learned mapping to raw config
    cfg = NormalizedSecurityConfig(vendor="Vendor-X")
    extracted_count = agent.apply_learned_mappings(
        vendor="Vendor-X",
        content="set xyz-timeout 900\nset system hostname sw-01",
        normalized_config=cfg
    )
    assert extracted_count == 1
    assert cfg.management.session_timeout_seconds == 900
    assert "management.session_timeout_seconds" in cfg.evidence_map
