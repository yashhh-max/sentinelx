"""Test AuditTrailService cryptographic hash-chain construction, 8-block verification, and tamper detection."""

import pytest
from app.services.audit_trail_service import AuditTrailService, GENESIS_PREV_HASH


def test_8_block_hash_chain_tamper_and_restoration_lifecycle():
    service = AuditTrailService()
    audit_id = "test-8-block-audit-100"

    # 1. Create an 8-block audit chain
    stages = [
        ("AUDIT_CREATED", "IngestionAgent", "v1.0.0", {"file": "edge.cfg", "sha256": "8f4e2b..."}),
        ("VENDOR_IDENTIFIED", "VendorIdentificationAgent", "v1.0.0", {"vendor": "Cisco", "conf": 0.99}),
        ("CONFIG_PARSED", "CiscoParser", "v1.0.0", {"lines": 120}),
        ("NORMALIZATION_COMPLETE", "NormalizationAgent", "v1.0.0", {"normalized": True}),
        ("COMPLIANCE_EVALUATED", "ComplianceAgent", "v1.0.0", {"score": 86.0}),
        ("RISK_CALCULATED", "RiskAgent", "v1.0.0", {"risk": "LOW"}),
        ("VERIFICATION_COMPLETE", "AdversarialVerifierAgent", "v1.0.0", {"verified": True}),
        ("REMEDIATION_CREATED", "RemediationAgent", "v1.0.0", {"actions": 2}),
    ]

    blocks = []
    for evt, agent, ver, payload in stages:
        blk = service.append_block(
            audit_id=audit_id,
            event_type=evt,
            agent_name=agent,
            agent_version=ver,
            payload=payload,
        )
        blocks.append(blk)

    assert len(blocks) == 8

    # 2. Verify chain is initially 100% VALID
    res = service.verify_chain(audit_id)
    assert res.valid is True
    assert res.blocks_checked == 8
    assert res.first_invalid_block is None
    assert len(res.errors) == 0

    # 3. Mutate one historical block (Block #5)
    original_payload_hash = blocks[4].payload_hash
    blocks[4].payload_hash = "deadbeef" * 8

    # 4. Runs verification again -> Confirms FAILS with first_invalid_block = 5
    tampered_res = service.verify_chain(audit_id)
    assert tampered_res.valid is False
    assert tampered_res.first_invalid_block == 5
    assert len(tampered_res.errors) >= 1
    assert "Payload hash mismatch" in tampered_res.errors[0]

    # 5. Restore the correct value
    blocks[4].payload_hash = original_payload_hash

    # 6. Confirms verification passes again!
    restored_res = service.verify_chain(audit_id)
    assert restored_res.valid is True
    assert restored_res.first_invalid_block is None
    assert len(restored_res.errors) == 0
