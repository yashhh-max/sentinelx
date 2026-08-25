"""
Unit and regression tests for Phase 10: Lexical Normalization, Context Stacks,
Legacy Cisco Dialects, Evidence Coverage, and All 8 Failure Scenarios.
"""

import pytest
from app.parsers.common.lexer import lexer, Lexer
from app.parsers.common.context import ContextTracker
from app.parsers.common.evidence import evidence_builder
from app.parsers.cisco_parser import cisco_parser, CiscoParser
from app.parsers.juniper_parser import juniper_parser, JuniperParser
from app.schemas.normalized_config import NormalizedSecurityConfig


def test_lexical_normalization_abbreviations():
    raw_cfg = "  ip ssh ver 2\n  exec-to 15 0\n  trans in ssh telnet"
    tokens = lexer.tokenize(raw_cfg)

    assert len(tokens) == 3
    assert tokens[0].normalized_line == "ip ssh version 2"
    assert tokens[1].normalized_line == "exec-timeout 15 0"
    assert tokens[2].normalized_line == "transport input ssh telnet"
    assert tokens[0].raw_line == "  ip ssh ver 2"


def test_context_tracker_stack():
    ctx = ContextTracker()
    assert ctx.current is None

    ctx.push("line vty 0 4", start_line=10)
    assert ctx.current == "line vty 0 4"
    assert ctx.is_in("line vty") is True
    assert ctx.is_in("interface") is False

    ctx.pop()
    assert ctx.current is None


def test_cisco_nxos_feature_aaa_and_ssh():
    nxos_cfg = """
hostname core-nxos-01
feature aaa
feature ssh
ssh server version 2
"""
    parsed = cisco_parser.parse(nxos_cfg, filename="core-nxos-01.cfg")
    assert parsed.authentication.aaa_enabled is True
    assert parsed.management.ssh.enabled is True
    assert parsed.management.ssh.version == 2
    assert "authentication.aaa_enabled" in parsed.evidence_map
    assert parsed.evidence_map["authentication.aaa_enabled"].line_start == 3


def test_cisco_exec_timeout_infinite_violation():
    cfg = """
line vty 0 4
 transport input ssh
 exec-timeout 0 0
"""
    parsed = cisco_parser.parse(cfg, filename="vty.cfg")
    # 0 0 is converted to 999999 (infinite timeout violation)
    assert parsed.management.session_timeout_seconds == 999999


def test_cisco_negation_handling():
    cfg = """
no service password-encryption
no aaa new-model
no ip http server
"""
    parsed = cisco_parser.parse(cfg, filename="negated.cfg")
    assert parsed.authentication.password_encryption_enabled is False
    assert parsed.authentication.aaa_enabled is False
    assert parsed.management.http_server_enabled is False


def test_juniper_telnet_and_ssh_hierarchy():
    junos_cfg = """
system {
    host-name border-srx;
    services {
        ssh {
            protocol-version v2;
        }
        telnet;
    }
}
"""
    parsed = juniper_parser.parse(junos_cfg, filename="border-srx.cfg")
    assert parsed.hostname == "border-srx"
    assert parsed.management.ssh.enabled is True
    assert parsed.management.ssh.version == 2
    assert parsed.management.telnet.enabled is True
    assert "management.telnet.enabled" in parsed.evidence_map


def test_evidence_coverage_calculation():
    cfg = """
hostname test-router
ip ssh version 2
service password-encryption
aaa new-model
logging host 198.51.100.10
"""
    parsed = cisco_parser.parse(cfg, filename="test.cfg")
    cov = evidence_builder.compute_evidence_coverage(parsed.evidence_map, total_expected_fields=5)
    assert cov >= 80.0


def test_legacy_cisco_logging_omitting_host():
    cfg = """
logging 198.51.100.22
"""
    parsed = cisco_parser.parse(cfg, filename="legacy_log.cfg")
    assert parsed.logging.syslog_enabled is True
    assert "198.51.100.22" in parsed.logging.syslog_servers
