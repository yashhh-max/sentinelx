"""Test deterministic parsers (Cisco, Juniper, Generic) and line-level evidence references."""

import pytest
import os
from app.parsers.cisco_parser import CiscoParser
from app.parsers.juniper_parser import JuniperParser
from app.parsers.generic_parser import GenericParser


def load_sample(folder: str, filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_configs", folder, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def test_cisco_parser():
    parser = CiscoParser()
    cisco_cfg = load_sample("cisco", "synthetic_cisco_ios_router.cfg")
    
    parsed = parser.parse(cisco_cfg, filename="synthetic_cisco_ios_router.cfg")
    assert parsed.vendor == "Cisco"
    assert parsed.os_family == "IOS"
    assert parsed.hostname == "edge-gw-01"
    assert parsed.management.ssh.enabled is True
    assert parsed.management.ssh.version == 1
    assert parsed.management.ssh.timeout_seconds == 120
    assert parsed.management.ssh.max_auth_retries == 3
    assert parsed.management.telnet.enabled is True
    assert parsed.authentication.aaa_enabled is False
    assert parsed.authentication.password_encryption_enabled is False
    assert parsed.logging.timestamp_log_enabled is True
    assert parsed.time_sync.ntp_enabled is True
    assert "192.0.2.100" in parsed.time_sync.ntp_servers

    # Evidence Map Verification
    assert "management.ssh.version" in parsed.evidence_map
    ev_ssh = parsed.evidence_map["management.ssh.version"]
    assert ev_ssh.value == 1
    assert ev_ssh.source_file == "synthetic_cisco_ios_router.cfg"
    assert ev_ssh.line_start > 0
    assert any("ip ssh version 1" in l for l in ev_ssh.raw_lines)


def test_juniper_parser():
    parser = JuniperParser()
    juniper_cfg = load_sample("juniper", "synthetic_juniper_srx_firewall.cfg")

    parsed = parser.parse(juniper_cfg, filename="synthetic_juniper_srx_firewall.cfg")
    assert parsed.vendor == "Juniper"
    assert parsed.os_family == "Junos"
    assert parsed.hostname == "srx-sec-01"
    assert parsed.management.ssh.enabled is True
    assert parsed.management.ssh.version == 2
    assert parsed.management.telnet.enabled is False
    assert parsed.management.https_server_enabled is True
    assert parsed.authentication.aaa_enabled is True
    assert parsed.logging.syslog_enabled is True
    assert "198.51.100.50" in parsed.logging.syslog_servers
    assert parsed.time_sync.ntp_enabled is True
    assert "192.0.2.123" in parsed.time_sync.ntp_servers

    # Evidence Map Verification
    assert "management.ssh.version" in parsed.evidence_map
    ev_ssh = parsed.evidence_map["management.ssh.version"]
    assert ev_ssh.value == 2
    assert ev_ssh.source_file == "synthetic_juniper_srx_firewall.cfg"
    assert ev_ssh.line_start > 0


def test_generic_parser_and_unknown_patterns():
    from app.agents.training import training_agent
    training_agent.clear_learned_mappings()
    parser = GenericParser()
    unknown_cfg = load_sample("unknown_vendor", "synthetic_vendor_x_switch.cfg")

    parsed = parser.parse(unknown_cfg, filename="synthetic_vendor_x_switch.cfg")
    assert "Vendor-X" in parsed.vendor
    assert parsed.hostname == "vx-core-sw01"
    assert parsed.management.ssh.enabled is True
    assert parsed.management.telnet.enabled is False
    assert parsed.logging.syslog_enabled is True

    # Check that UnknownPatternCase was captured for 'set xyz-timeout 900'
    assert len(parsed.unknown_patterns) >= 1
    pattern = parsed.unknown_patterns[0]
    assert "set xyz-timeout 900" in pattern.raw_command
    assert pattern.candidate_value == 900
    assert pattern.candidate_field is None  # MUST remain None until human teaching loop
    assert pattern.confidence == 0.25
    assert "Session Timeout" in pattern.suggested_meanings
