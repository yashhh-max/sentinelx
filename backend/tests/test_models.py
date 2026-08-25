"""Test Database Models CRUD operations."""

import pytest
from sqlalchemy import select
from app.models.audit import Vendor, Device, Audit, AuditFile
from app.models.learned_mapping import LearnedMapping
from app.models.evidence import EvidenceRecord
from app.core.security import calculate_sha256, calculate_evidence_hash


@pytest.mark.asyncio
async def test_create_vendor_and_device(db_session):
    vendor = Vendor(
        name="Cisco Systems",
        slug="cisco",
        os_family="IOS",
        is_known=True
    )
    db_session.add(vendor)
    await db_session.flush()

    device = Device(
        hostname="core-router-01",
        ip_address="192.168.1.1",
        vendor_id=vendor.id,
        device_type="router",
        criticality="CRITICAL"
    )
    db_session.add(device)
    await db_session.commit()

    result = await db_session.execute(select(Device).where(Device.hostname == "core-router-01"))
    fetched = result.scalar_one()
    assert fetched.hostname == "core-router-01"
    assert fetched.vendor_id == vendor.id


@pytest.mark.asyncio
async def test_learned_mapping_persistence(db_session):
    mapping = LearnedMapping(
        vendor_name="Vendor-X",
        raw_syntax_pattern="set xyz-timeout {val}",
        raw_command_example="set xyz-timeout 900",
        target_field="management.session_timeout",
        value_type="integer",
        value_unit="seconds",
        context_domain="management",
        confidence=1.0,
        created_by="secops_admin"
    )
    db_session.add(mapping)
    await db_session.commit()

    result = await db_session.execute(select(LearnedMapping).where(LearnedMapping.vendor_name == "Vendor-X"))
    fetched = result.scalar_one()
    assert fetched.target_field == "management.session_timeout"
    assert fetched.raw_command_example == "set xyz-timeout 900"


@pytest.mark.asyncio
async def test_evidence_hash_chain(db_session):
    audit = Audit(
        title="Edge Security Audit",
        status="COMPLETED",
        framework="CIS",
        compliance_score=85.0
    )
    db_session.add(audit)
    await db_session.flush()

    genesis_hash = calculate_sha256("GENESIS_BLOCK")
    ev1_hash = calculate_evidence_hash(genesis_hash, "INGESTION", "file_checksum", "2026-08-25T00:00:00Z")

    record1 = EvidenceRecord(
        audit_id=audit.id,
        sequence_num=1,
        stage="INGESTION",
        evidence_ref="EV-101",
        previous_hash=genesis_hash,
        record_hash=ev1_hash,
        payload_summary={"file": "router.cfg", "lines": 120}
    )
    db_session.add(record1)
    await db_session.commit()

    result = await db_session.execute(select(EvidenceRecord).where(EvidenceRecord.audit_id == audit.id))
    fetched = result.scalar_one()
    assert fetched.evidence_ref == "EV-101"
    assert fetched.record_hash == ev1_hash
