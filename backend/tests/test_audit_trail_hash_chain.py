"""Test AuditTrailService cryptographic hash-chain construction and verification."""

import pytest
from app.services.audit_trail_service import AuditTrailService, GENESIS_PREV_HASH


def test_hash_chain_construction_and_verification():
    service = AuditTrailService()
    audit_id = "test-chain-audit-1"

    # Append 3 consecutive execution blocks
    b1 = service.append_block(audit_id, "ingestion", "IngestionAgent", {"status": "completed"})
    assert b1.previous_block_hash == GENESIS_PREV_HASH
    assert len(b1.block_hash) == 64

    b2 = service.append_block(audit_id, "vendor_id", "VendorIdentificationAgent", {"vendor": "Cisco"})
    assert b2.previous_block_hash == b1.block_hash

    b3 = service.append_block(audit_id, "compliance", "ComplianceAgent", {"score": 20.0})
    assert b3.previous_block_hash == b2.block_hash

    # Verify chain integrity
    res = service.verify_chain(audit_id)
    assert res.chain_intact is True
    assert res.blocks_evaluated == 3
    assert res.genesis_hash == b1.block_hash
    assert res.latest_hash == b3.block_hash
    assert res.tamper_detected_at_block is None


def test_tampered_block_detection():
    service = AuditTrailService()
    audit_id = "test-tamper-audit-2"

    b1 = service.append_block(audit_id, "ingestion", "IngestionAgent", {"status": "completed"})
    b2 = service.append_block(audit_id, "vendor_id", "VendorIdentificationAgent", {"vendor": "Cisco"})

    # Tamper with block payload hash
    b2.stage_payload_hash = "0000000000000000000000000000000000000000000000000000000000000000"

    res = service.verify_chain(audit_id)
    assert res.chain_intact is False
    assert res.tamper_detected_at_block == 2
