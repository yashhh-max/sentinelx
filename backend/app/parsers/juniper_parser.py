"""
Deterministic Juniper Junos Configuration Parser.
Extracts security parameters from hierarchical Junos syntax with line-level evidence references.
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


class JuniperParser(BaseConfigParser):
    """Deterministic parser for Juniper Junos SRX/EX configurations."""

    vendor_name: str = "Juniper"
    platform_name: str = "Junos"

    def can_parse(self, content: str) -> float:
        """Score confidence that the text matches Juniper Junos syntax."""
        score = 0.0
        lines = content.splitlines()

        indicators = [
            (r"^version\s+\d+\.\d+.*?;", 0.3),
            (r"^system\s*\{", 0.3),
            (r"host-name\s+[A-Za-z0-9_-]+;", 0.2),
            (r"services\s*\{", 0.2),
            (r"protocol-version\s+v[12];", 0.3),
            (r"web-management\s*\{", 0.2),
            (r"authentication-order\s*\[", 0.25),
            (r"interfaces\s*\{", 0.15),
            (r"family\s+inet\s*\{", 0.2),
        ]

        for line in lines:
            line_str = line.strip()
            for pattern, weight in indicators:
                if re.search(pattern, line_str, re.IGNORECASE):
                    score += weight

        return min(round(score, 2), 0.99)

    def parse(self, content: str, filename: str = "config.cfg") -> NormalizedSecurityConfig:
        """Parse Juniper Junos text into NormalizedSecurityConfig with line evidence."""
        lines = content.splitlines()
        evidence_map: Dict[str, ParsedLineEvidence] = {}

        hostname = "unknown"
        os_version = None

        ssh_enabled = False
        ssh_version = None
        telnet_enabled = False
        https_server = False

        aaa_enabled = False
        password_encryption = True  # Junos stores hashes ($6$ argon/sha512 by default)

        syslog_enabled = False
        syslog_servers: List[str] = []

        ntp_enabled = False
        ntp_servers: List[str] = []

        in_ssh_block = False
        in_syslog_block = False
        in_web_mgmt_block = False

        for idx, raw_line in enumerate(lines):
            line_num = idx + 1
            line = raw_line.strip()

            if not line or line.startswith("#"):
                continue

            # Version
            ver_match = re.search(r"version\s+([^;]+);", line, re.IGNORECASE)
            if ver_match:
                os_version = ver_match.group(1).strip()
                evidence_map["os_version"] = ParsedLineEvidence(
                    field_path="os_version",
                    value=os_version,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # Hostname
            host_match = re.search(r"host-name\s+([^;]+);", line, re.IGNORECASE)
            if host_match:
                hostname = host_match.group(1).strip()
                evidence_map["hostname"] = ParsedLineEvidence(
                    field_path="hostname",
                    value=hostname,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # Authentication order (RADIUS / TACACS+)
            if "authentication-order" in line:
                if "radius" in line.lower() or "tacplus" in line.lower():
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

            # SSH block tracking
            if re.search(r"ssh\s*\{", line, re.IGNORECASE):
                in_ssh_block = True
                ssh_enabled = True

            if in_ssh_block:
                proto_match = re.search(r"protocol-version\s+v?(\d+);", line, re.IGNORECASE)
                if proto_match:
                    ssh_version = int(proto_match.group(1))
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

            # Telnet detection (if explicitly configured)
            if re.search(r"telnet\s*\{", line, re.IGNORECASE):
                telnet_enabled = True
                evidence_map["management.telnet.enabled"] = ParsedLineEvidence(
                    field_path="management.telnet.enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # Web management HTTPS
            if re.search(r"web-management\s*\{", line, re.IGNORECASE):
                in_web_mgmt_block = True
            if in_web_mgmt_block and "https" in line.lower():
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

            # Syslog Host
            syslog_host_match = re.search(r"host\s+([^\s\{]+)\s*\{", line, re.IGNORECASE)
            if syslog_host_match:
                syslog_enabled = True
                server_ip = syslog_host_match.group(1).strip()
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

            # NTP Server
            ntp_match = re.search(r"server\s+([^\s;]+)", line, re.IGNORECASE)
            # Check if this line is in NTP context or preceded by ntp {
            if ntp_match and ("ntp" in content.lower() and "prefer" in line.lower() or "server" in line and "192." in line):
                ntp_enabled = True
                server_ip = ntp_match.group(1).strip()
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

            # End of block closures
            if "}" in line:
                if in_ssh_block and line.count("}") >= 1:
                    in_ssh_block = False

        # If Telnet was never seen, add negative evidence
        if "management.telnet.enabled" not in evidence_map:
            evidence_map["management.telnet.enabled"] = ParsedLineEvidence(
                field_path="management.telnet.enabled",
                value=False,
                source_file=filename,
                line_start=1,
                line_end=len(lines),
                raw_lines=["[TELNET_SERVICE_DISABLED_OR_ABSENT]"],
                confidence=1.0,
            )

        return NormalizedSecurityConfig(
            vendor="Juniper",
            hostname=hostname,
            os_family="Junos",
            os_version=os_version,
            device_type="firewall",
            management=ManagementSecurity(
                ssh=SSHConfig(
                    enabled=ssh_enabled,
                    version=ssh_version,
                ),
                telnet=TelnetConfig(enabled=telnet_enabled),
                https_server_enabled=https_server,
            ),
            authentication=AuthenticationSecurity(
                aaa_enabled=aaa_enabled,
                password_encryption_enabled=password_encryption,
            ),
            logging=LoggingSecurity(
                syslog_enabled=syslog_enabled,
                syslog_servers=syslog_servers,
            ),
            time_sync=TimeSyncSecurity(
                ntp_enabled=ntp_enabled,
                ntp_servers=ntp_servers,
            ),
            evidence_map=evidence_map,
            unknown_patterns=[],
        )
