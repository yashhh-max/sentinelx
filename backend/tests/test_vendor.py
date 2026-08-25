"""Test VendorIdentificationAgent deterministic detection and confidence scoring."""

import pytest
import os
from app.agents.vendor import VendorIdentificationAgent


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


@pytest.mark.asyncio
async def test_vendor_cisco_detection():
    agent = VendorIdentificationAgent()
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")

    result = await agent.execute({"content": cisco_cfg, "filename": "cisco.cfg"}, audit_id="audit-vend-1")
    assert result.status == "completed"
    assert result.confidence >= 0.85
    assert result.data["vendor"] == "Cisco"
    assert result.data["platform"] == "IOS"
    assert result.data["matched_parser"] == "CiscoParser"
    assert result.data["method"] == "deterministic"
    assert "EV-VEND-CISCO" in result.evidence_refs


@pytest.mark.asyncio
async def test_vendor_juniper_detection():
    agent = VendorIdentificationAgent()
    juniper_cfg = load_sample("juniper", "synthetic_juniper_srx_firewall.cfg")

    result = await agent.execute({"content": juniper_cfg, "filename": "juniper.cfg"}, audit_id="audit-vend-2")
    assert result.status == "completed"
    assert result.confidence >= 0.85
    assert result.data["vendor"] == "Juniper"
    assert result.data["platform"] == "Junos"
    assert result.data["matched_parser"] == "JuniperParser"
    assert result.data["method"] == "deterministic"
    assert "EV-VEND-JUNIPER" in result.evidence_refs


@pytest.mark.asyncio
async def test_vendor_unknown_detection():
    agent = VendorIdentificationAgent()
    unknown_cfg = load_sample("unknown_vendor", "synthetic_vendor_x_switch.cfg")

    result = await agent.execute({"content": unknown_cfg, "filename": "vendor_x.cfg"}, audit_id="audit-vend-3")
    assert result.status == "completed"
    assert result.confidence < 0.60
    assert "Vendor-X" in result.data["vendor"] or result.data["vendor"] == "UNKNOWN"
    assert result.data["matched_parser"] == "GenericParser"
    assert result.data["method"] == "deterministic+fallback"
    assert "EV-VEND-UNKNOWN" in result.evidence_refs
