"""
Deterministic Cisco IOS Configuration Parser.
Extracts security parameters with 1-indexed line-level evidence references.
"""

import re
from typing import Dict, List, Optional
from app.parsers.base_parser import BaseConfigParser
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
    """Deterministic parser for Cisco IOS / IOS-XE configurations."""

    vendor_name: str = "Cisco"
    platform_name: str = "IOS"

    def can_parse(self, content: str) -> float:
        """Score confidence that the text matches Cisco IOS syntax."""
        score = 0.0
        lines = content.splitlines()
        
        # Key Cisco IOS syntax indicators
        indicators = [
            (r"^!\s*$", 0.1),
            (r"^version\s+\d+\.\d+", 0.3),
            (r"^hostname\s+[A-Za-z0-9_-]+", 0.2),
            (r"^service\s+timestamps", 0.15),
            (r"^no\s+service\s+password-encryption|^service\s+password-encryption", 0.2),
            (r"^line\s+vty\s+\d+", 0.2),
            (r"^ip\s+ssh\s+version", 0.25),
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
        """Parse Cisco IOS text into NormalizedSecurityConfig with line evidence."""
        lines = content.splitlines()
        evidence_map: Dict[str, ParsedLineEvidence] = {}

        # Default normalized security structures
        hostname = "unknown"
        os_version = None
        
        ssh_enabled = False
        ssh_version = None
        ssh_timeout = None
        ssh_retries = None
        
        telnet_enabled = False
        http_server = False
        https_server = False
        
        aaa_enabled = False
        password_encryption = False
        
        syslog_enabled = False
        syslog_servers: List[str] = []
        timestamp_logging = False
        
        ntp_enabled = False
        ntp_servers: List[str] = []

        in_vty_block = False
        vty_start_line = 0

        for idx, raw_line in enumerate(lines):
            line_num = idx + 1
            line = raw_line.strip()

            # Skip empty lines
            if not line:
                continue

            # Hostname
            host_match = re.match(r"^hostname\s+([^\s]+)", line, re.IGNORECASE)
            if host_match:
                hostname = host_match.group(1)
                evidence_map["hostname"] = ParsedLineEvidence(
                    field_path="hostname",
                    value=hostname,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # OS Version
            ver_match = re.match(r"^version\s+([^\s]+)", line, re.IGNORECASE)
            if ver_match:
                os_version = ver_match.group(1)
                evidence_map["os_version"] = ParsedLineEvidence(
                    field_path="os_version",
                    value=os_version,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # Password Encryption
            if re.match(r"^service\s+password-encryption", line, re.IGNORECASE):
                password_encryption = True
                evidence_map["authentication.password_encryption_enabled"] = ParsedLineEvidence(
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
                evidence_map["authentication.password_encryption_enabled"] = ParsedLineEvidence(
                    field_path="authentication.password_encryption_enabled",
                    value=False,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # SSH Version
            ssh_ver_match = re.match(r"^ip\s+ssh\s+version\s+(\d+)", line, re.IGNORECASE)
            if ssh_ver_match:
                ssh_enabled = True
                ssh_version = int(ssh_ver_match.group(1))
                evidence_map["management.ssh.version"] = ParsedLineEvidence(
                    field_path="management.ssh.version",
                    value=ssh_version,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
                evidence_map["management.ssh.enabled"] = ParsedLineEvidence(
                    field_path="management.ssh.enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # SSH Timeout
            ssh_to_match = re.match(r"^ip\s+ssh\s+time-out\s+(\d+)", line, re.IGNORECASE)
            if ssh_to_match:
                ssh_timeout = int(ssh_to_match.group(1))
                evidence_map["management.ssh.timeout_seconds"] = ParsedLineEvidence(
                    field_path="management.ssh.timeout_seconds",
                    value=ssh_timeout,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # SSH Retries
            ssh_retries_match = re.match(r"^ip\s+ssh\s+authentication-retries\s+(\d+)", line, re.IGNORECASE)
            if ssh_retries_match:
                ssh_retries = int(ssh_retries_match.group(1))
                evidence_map["management.ssh.max_auth_retries"] = ParsedLineEvidence(
                    field_path="management.ssh.max_auth_retries",
                    value=ssh_retries,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # Line VTY Block & Transport Input
            if re.match(r"^line\s+vty\s+\d+", line, re.IGNORECASE):
                in_vty_block = True
                vty_start_line = line_num
            elif in_vty_block and (line.startswith("line ") or line.startswith("interface ") or line == "!"):
                in_vty_block = False

            if in_vty_block:
                transport_match = re.match(r"^transport\s+input\s+(.*)", line, re.IGNORECASE)
                if transport_match:
                    protocols = transport_match.group(1).lower()
                    if "telnet" in protocols or "all" in protocols:
                        telnet_enabled = True
                    if "ssh" in protocols:
                        ssh_enabled = True

                    evidence_map["management.telnet.enabled"] = ParsedLineEvidence(
                        field_path="management.telnet.enabled",
                        value=telnet_enabled,
                        source_file=filename,
                        line_start=line_num,
                        line_end=line_num,
                        raw_lines=[raw_line],
                        confidence=1.0,
                    )

            # AAA Configuration
            if re.match(r"^aaa\s+new-model", line, re.IGNORECASE):
                aaa_enabled = True
                evidence_map["authentication.aaa_enabled"] = ParsedLineEvidence(
                    field_path="authentication.aaa_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
            elif re.match(r"^no\s+aaa\s+new-model", line, re.IGNORECASE):
                aaa_enabled = False
                evidence_map["authentication.aaa_enabled"] = ParsedLineEvidence(
                    field_path="authentication.aaa_enabled",
                    value=False,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # HTTP Management
            if re.match(r"^ip\s+http\s+server", line, re.IGNORECASE):
                http_server = True
                evidence_map["management.http_server_enabled"] = ParsedLineEvidence(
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
                evidence_map["management.http_server_enabled"] = ParsedLineEvidence(
                    field_path="management.http_server_enabled",
                    value=False,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            if re.match(r"^ip\s+http\s+secure-server", line, re.IGNORECASE):
                https_server = True
                evidence_map["management.https_server_enabled"] = ParsedLineEvidence(
                    field_path="management.https_server_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )
            elif re.match(r"^no\s+ip\s+http\s+secure-server", line, re.IGNORECASE):
                https_server = False
                evidence_map["management.https_server_enabled"] = ParsedLineEvidence(
                    field_path="management.https_server_enabled",
                    value=False,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # Logging & Timestamps
            if re.match(r"^service\s+timestamps\s+log", line, re.IGNORECASE):
                timestamp_logging = True
                evidence_map["logging.timestamp_log_enabled"] = ParsedLineEvidence(
                    field_path="logging.timestamp_log_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            log_host_match = re.match(r"^logging\s+(?:host\s+)?([^\s]+)", line, re.IGNORECASE)
            if log_host_match and not line.lower().startswith("logging buffered") and not line.lower().startswith("logging console"):
                syslog_enabled = True
                server_ip = log_host_match.group(1)
                syslog_servers.append(server_ip)
                evidence_map["logging.syslog_enabled"] = ParsedLineEvidence(
                    field_path="logging.syslog_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # NTP Servers
            ntp_match = re.match(r"^ntp\s+server\s+([^\s]+)", line, re.IGNORECASE)
            if ntp_match:
                ntp_enabled = True
                server_ip = ntp_match.group(1)
                ntp_servers.append(server_ip)
                evidence_map["time_sync.ntp_enabled"] = ParsedLineEvidence(
                    field_path="time_sync.ntp_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

        # Default evidence for negative/missing attributes if not explicitly found
        if "logging.syslog_enabled" not in evidence_map:
            evidence_map["logging.syslog_enabled"] = ParsedLineEvidence(
                field_path="logging.syslog_enabled",
                value=False,
                source_file=filename,
                line_start=1,
                line_end=len(lines),
                raw_lines=["[NO_CENTRAL_LOGGING_HOST_CONFIGURED]"],
                confidence=1.0,
            )

        return NormalizedSecurityConfig(
            vendor="Cisco",
            hostname=hostname,
            os_family="IOS",
            os_version=os_version,
            device_type="router",
            management=ManagementSecurity(
                ssh=SSHConfig(
                    enabled=ssh_enabled,
                    version=ssh_version,
                    timeout_seconds=ssh_timeout,
                    max_auth_retries=ssh_retries,
                ),
                telnet=TelnetConfig(enabled=telnet_enabled),
                http_server_enabled=http_server,
                https_server_enabled=https_server,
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
            unknown_patterns=[],
        )
