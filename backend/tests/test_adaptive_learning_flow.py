"""
End-to-End Test for 'Teach Once. Audit Forever.' Lifecycle.
Verifies unfamiliar syntax detection, human training loop, persistent memory, and subsequent zero-friction audits.
"""

import pytest
import os
from app.parsers.generic_parser import GenericParser
from app.agents.training import training_agent


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_teach_once_audit_forever_lifecycle():
    vendor_x_cfg = load_sample("unknown_vendor", "synthetic_vendor_x_switch.cfg")
    parser = GenericParser()

    # Step 1: Initial Ingestion & Parse - contains unknown pattern
    initial_parsed = parser.parse(vendor_x_cfg, filename="synthetic_vendor_x_switch.cfg")
    assert len(initial_parsed.unknown_patterns) >= 1
    unseen_cmd = initial_parsed.unknown_patterns[0].raw_command
    assert "set xyz-timeout 900" in unseen_cmd

    # Step 2: Formulate AI hypothesis & Human confirms mapping
    proposal = training_agent.propose_unknown_pattern(
        raw_pattern=unseen_cmd,
        vendor="Vendor-X"
    )
    assert proposal.candidate_field == "management.session_timeout_seconds"

    # Human confirms mapping
    train_res = await training_agent.execute({
        "proposal_id": proposal.proposal_id,
        "vendor": "Vendor-X",
        "raw_pattern": unseen_cmd,
        "confirmed_field": "management.session_timeout_seconds",
        "reviewer_name": "Senior SecOps Engineer",
        "notes": "Confirmed session timeout directive for ProprietaryNOS"
    })
    assert train_res.status == "completed"

    # Step 3: Re-audit Device 1 - Now parses deterministically with 1.0 confidence!
    re_parsed = parser.parse(vendor_x_cfg, filename="synthetic_vendor_x_switch.cfg")
    assert re_parsed.management.session_timeout_seconds == 900
    assert "management.session_timeout_seconds" in re_parsed.evidence_map
    assert re_parsed.evidence_map["management.session_timeout_seconds"].confidence == 1.0

    # Step 4: Audit a DIFFERENT Device 2 from Vendor-X with different timeout value
    different_device_cfg = (
        'vendor-type "Vendor-X"\n'
        'system hostname dist-switch-02\n'
        'set xyz-timeout 600\n'
        'enable legacy-telnet-daemon false\n'
    )
    device2_parsed = parser.parse(different_device_cfg, filename="dist-sw-02.cfg")
    # Automatically parsed with zero human prompt!
    assert device2_parsed.management.session_timeout_seconds == 600
    assert device2_parsed.evidence_map["management.session_timeout_seconds"].value == 600
