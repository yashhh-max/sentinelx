"""
Deterministic Cisco IOS, IOS-XE, and NX-OS Configuration Parser.
Layered parsing with lexical normalization, context tracking, alias expansion, and 1-indexed line evidence.
"""

import re
from typing import Dict, List, Optional
from app.parsers.base_parser import BaseConfigParser
from app.parsers.common.lexer import lexer, LexicalToken
from app.parsers.common.context import ContextTracker
from app.parsers.common.evidence import evidence_builder
from app.parsers.cisco_aliases import CISCO_ALIAS_REGISTRY
from app.schemas.normalized_config import (
    NormalizedSecurityConfig,
    ParsedLineEvidence,
    ManagementSecurity,
    SSHConfig,
    TelnetConfig,
    AuthenticationSecurity,
    LoggingSecurity,
    TimeSyncSecurity,
)


class CiscoParser(BaseConfigParser):
    """Deterministic parser for Cisco IOS, IOS-XE, and NX-OS configurations."""

    vendor_name: str = "Cisco"
    platform_name: str = "IOS-XE"

    def can_parse(self, content: str) -> float:
        """Score confidence that the text matches Cisco IOS / NX-OS syntax."""
        score = 0.0
        lines = content.splitlines()

        indicators = [
            (r"^!\s*$", 0.1),
            (r"^version\s+\d+\.\d+", 0.3),
            (r"^hostname\s+[A-Za-z0-9_-]+", 0.2),
            (r"^service\s+timestamps", 0.15),
            (r"^no\s+service\s+password-encryption|^service\s+password-encryption", 0.2),
            (r"^line\s+vty\s+\d+", 0.2),
            (r"^ip\s+ssh\s+version", 0.25),
            (r"^feature\s+(aaa|ssh|telnet)", 0.3),
            (r"^interface\s+(GigabitEthernet|FastEthernet|TenGigabitEthernet|Ethernet)\d+", 0.2),
            (r"^boot-start-marker", 0.15),
        ]

        for line in lines:
            line_str = line.strip()
            for pattern, weight in indicators:
                if re.search(pattern, line_str, re.IGNORECASE):
                    score += weight

        return min(round(score, 2), 0.99)

    def parse(self, content: str, filename: str = "config.cfg") -> NormalizedSecurityConfig:
        """Parse Cisco configuration text into NormalizedSecurityConfig with complete line evidence."""
        tokens = lexer.tokenize(content)
        evidence_map: Dict[str, ParsedLineEvidence] = {}
        context = ContextTracker()

        hostname = "unknown"
        os_version = None

        ssh_enabled = False
        ssh_version = None
        ssh_timeout = None
        ssh_retries = None

        telnet_enabled = False
        http_server = False
        https_server = False
        session_timeout: Optional[int] = None

        aaa_enabled = False
        password_encryption = False

        syslog_enabled = False
        syslog_servers: List[str] = []
        timestamp_logging = False

        ntp_enabled = False
        ntp_servers: List[str] = []

        for token in tokens:
            if token.is_empty or token.is_comment:
                continue

            line = token.normalized_line
            line_num = token.line_number
            raw_line = token.raw_line

            # 1. Context Tracking (line vty, interface, etc.)
            if re.match(r"^line\s+(?:vty|con|aux)\s+", line, re.IGNORECASE):
                context.push(name=line, start_line=line_num, indent_level=token.indent_level)
            elif re.match(r"^interface\s+", line, re.IGNORECASE):
                context.push(name=line, start_line=line_num, indent_level=token.indent_level)
            elif line.startswith("!") or (token.indent_level == 0 and not line.startswith(" ")):
                if context.current and not line.startswith("line ") and not line.startswith("interface "):
                    if not line.startswith("transport ") and not line.startswith("exec-timeout ") and not line.startswith("login "):
                        context.clear()

            # 2. Hostname
            host_match = re.match(r"^hostname\s+([^\s]+)", line, re.IGNORECASE)
            if host_match:
                hostname = host_match.group(1)
                evidence_map["hostname"] = evidence_builder.create(
                    field_path="hostname",
                    value=hostname,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 3. OS Version
            ver_match = re.match(r"^version\s+([^\s]+)", line, re.IGNORECASE)
            if ver_match:
                os_version = ver_match.group(1)
                evidence_map["os_version"] = evidence_builder.create(
                    field_path="os_version",
                    value=os_version,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 4. Password Encryption
            if re.match(r"^service\s+password-encryption", line, re.IGNORECASE):
                password_encryption = True
                evidence_map["authentication.password_encryption_enabled"] = evidence_builder.create(
                    field_path="authentication.password_encryption_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
            elif re.match(r"^no\s+service\s+password-encryption", line, re.IGNORECASE):
                password_encryption = False
                evidence_map["authentication.password_encryption_enabled"] = evidence_builder.create(
                    field_path="authentication.password_encryption_enabled",
                    value=False,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 5. SSH Version (IOS & NX-OS & aliases)
            ssh_ver_match = re.match(r"^(?:ip\s+ssh\s+version|ssh\s+server\s+version)\s+(\d+)", line, re.IGNORECASE)
            if ssh_ver_match:
                ssh_enabled = True
                ssh_version = int(ssh_ver_match.group(1))
                evidence_map["management.ssh.version"] = evidence_builder.create(
                    field_path="management.ssh.version",
                    value=ssh_version,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
                evidence_map["management.ssh.enabled"] = evidence_builder.create(
                    field_path="management.ssh.enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
            elif re.match(r"^feature\s+ssh", line, re.IGNORECASE):
                ssh_enabled = True
                if ssh_version is None:
                    ssh_version = 2
                evidence_map["management.ssh.enabled"] = evidence_builder.create(
                    field_path="management.ssh.enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=0.98,
                )

            # 6. SSH Timeout & Retries
            ssh_to_match = re.match(r"^ip\s+ssh\s+time-out\s+(\d+)", line, re.IGNORECASE)
            if ssh_to_match:
                ssh_timeout = int(ssh_to_match.group(1))
                evidence_map["management.ssh.timeout_seconds"] = evidence_builder.create(
                    field_path="management.ssh.timeout_seconds",
                    value=ssh_timeout,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            ssh_retries_match = re.match(r"^ip\s+ssh\s+authentication-retries\s+(\d+)", line, re.IGNORECASE)
            if ssh_retries_match:
                ssh_retries = int(ssh_retries_match.group(1))
                evidence_map["management.ssh.max_auth_retries"] = evidence_builder.create(
                    field_path="management.ssh.max_auth_retries",
                    value=ssh_retries,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 7. Line VTY Context: Transport Input & Exec Timeout
            if context.is_in("line vty") or re.match(r"^transport\s+input\s+", line, re.IGNORECASE):
                transport_match = re.match(r"^transport\s+input\s+(.*)", line, re.IGNORECASE)
                if transport_match:
                    protocols = transport_match.group(1).lower()
                    if "telnet" in protocols or "all" in protocols:
                        telnet_enabled = True
                    if "ssh" in protocols:
                        ssh_enabled = True

                    evidence_map["management.telnet.enabled"] = evidence_builder.create(
                        field_path="management.telnet.enabled",
                        value=telnet_enabled,
                        source_file=filename,
                        line_start=line_num,
                        line_end=line_num,
                        raw_lines=[raw_line],
                        confidence=1.0,
                    )

            # Exec-Timeout
            exec_to_match = re.match(r"^exec-timeout\s+(\d+)(?:\s+(\d+))?", line, re.IGNORECASE)
            if exec_to_match:
                mins = int(exec_to_match.group(1))
                secs = int(exec_to_match.group(2)) if exec_to_match.group(2) else 0
                if mins == 0 and secs == 0:
                    # exec-timeout 0 0 means infinite timeout (security violation)
                    session_timeout = 999999
                else:
                    session_timeout = (mins * 60) + secs

                evidence_map["management.session_timeout_seconds"] = evidence_builder.create(
                    field_path="management.session_timeout_seconds",
                    value=session_timeout,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 8. AAA Configuration (IOS `aaa new-model` and NX-OS `feature aaa`)
            if re.match(r"^aaa\s+new-model", line, re.IGNORECASE) or re.match(r"^feature\s+aaa", line, re.IGNORECASE):
                aaa_enabled = True
                evidence_map["authentication.aaa_enabled"] = evidence_builder.create(
                    field_path="authentication.aaa_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
            elif re.match(r"^no\s+aaa\s+new-model", line, re.IGNORECASE) or re.match(r"^no\s+feature\s+aaa", line, re.IGNORECASE):
                aaa_enabled = False
                evidence_map["authentication.aaa_enabled"] = evidence_builder.create(
                    field_path="authentication.aaa_enabled",
                    value=False,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 9. HTTP / HTTPS Management
            if re.match(r"^ip\s+http\s+server", line, re.IGNORECASE):
                http_server = True
                evidence_map["management.http_server_enabled"] = evidence_builder.create(
                    field_path="management.http_server_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
            elif re.match(r"^no\s+ip\s+http\s+server", line, re.IGNORECASE):
                http_server = False
                evidence_map["management.http_server_enabled"] = evidence_builder.create(
                    field_path="management.http_server_enabled",
                    value=False,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 10. Logging & Timestamps (Standard and Legacy)
            if re.match(r"^service\s+timestamps\s+log", line, re.IGNORECASE):
                timestamp_logging = True
                evidence_map["logging.timestamp_log_enabled"] = evidence_builder.create(
                    field_path="logging.timestamp_log_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            log_host_match = re.match(r"^logging\s+host\s+([^\s]+)", line, re.IGNORECASE)
            if not log_host_match:
                # Legacy IOS syntax: logging <ip_address>
                legacy_match = re.match(r"^logging\s+(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})", line, re.IGNORECASE)
                if legacy_match:
                    log_host_match = legacy_match

            if log_host_match:
                syslog_enabled = True
                server_ip = log_host_match.group(1)
                syslog_servers.append(server_ip)
                evidence_map["logging.syslog_enabled"] = evidence_builder.create(
                    field_path="logging.syslog_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 11. NTP Servers
            ntp_match = re.match(r"^ntp\s+server\s+([^\s]+)", line, re.IGNORECASE)
            if ntp_match:
                ntp_enabled = True
                server_ip = ntp_match.group(1)
                ntp_servers.append(server_ip)
                evidence_map["time_sync.ntp_enabled"] = evidence_builder.create(
                    field_path="time_sync.ntp_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

        return NormalizedSecurityConfig(
            vendor="Cisco",
            os_family="IOS",
            platform="IOS-XE",
            hostname=hostname,
            os_version=os_version,
            management=ManagementSecurity(
                ssh=SSHConfig(
                    enabled=ssh_enabled,
                    version=ssh_version,
                    timeout_seconds=ssh_timeout,
                    max_auth_retries=ssh_retries,
                ),
                telnet=TelnetConfig(
                    enabled=telnet_enabled
                ),
                http_server_enabled=http_server,
                https_server_enabled=https_server,
                session_timeout_seconds=session_timeout,
            ),
            authentication=AuthenticationSecurity(
                aaa_enabled=aaa_enabled,
                password_encryption_enabled=password_encryption,
            ),
            logging=LoggingSecurity(
                syslog_enabled=syslog_enabled,
                syslog_servers=syslog_servers,
                timestamp_log_enabled=timestamp_logging,
            ),
            time_sync=TimeSyncSecurity(
                ntp_enabled=ntp_enabled,
                ntp_servers=ntp_servers,
            ),
            evidence_map=evidence_map,
        )


cisco_parser = CiscoParser()
