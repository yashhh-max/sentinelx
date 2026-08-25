"""
Deterministic Juniper Junos Configuration Parser.
Layered parsing with block context tracking, service hierarchy resolution, and 1-indexed line evidence.
"""

import re
from typing import Dict, List, Optional
from app.parsers.base_parser import BaseConfigParser
from app.parsers.common.lexer import lexer
from app.parsers.common.context import ContextTracker
from app.parsers.common.evidence import evidence_builder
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
    """Deterministic parser for Juniper Junos SRX/EX/MX configurations."""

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
        tokens = lexer.tokenize(content)
        evidence_map: Dict[str, ParsedLineEvidence] = {}
        context = ContextTracker()

        hostname = "unknown"
        os_version = None

        ssh_enabled = False
        ssh_version = None
        telnet_enabled = False
        https_server = False

        aaa_enabled = False
        password_encryption = True  # Junos uses sha-512/argon hashes by default

        syslog_enabled = False
        syslog_servers: List[str] = []

        ntp_enabled = False
        ntp_servers: List[str] = []

        for token in tokens:
            if token.is_empty or token.is_comment:
                continue

            line = token.normalized_line
            line_num = token.line_number
            raw_line = token.raw_line

            # Block context tracking
            if "{" in line:
                block_name = line.split("{")[0].strip()
                context.push(name=block_name, start_line=line_num, indent_level=token.indent_level)
            if "}" in line:
                context.pop()

            # 1. Version
            ver_match = re.search(r"version\s+([^;]+);", line, re.IGNORECASE)
            if ver_match:
                os_version = ver_match.group(1).strip()
                evidence_map["os_version"] = evidence_builder.create(
                    field_path="os_version",
                    value=os_version,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 2. Hostname
            host_match = re.search(r"host-name\s+([^;]+);", line, re.IGNORECASE)
            if host_match:
                hostname = host_match.group(1).strip()
                evidence_map["hostname"] = evidence_builder.create(
                    field_path="hostname",
                    value=hostname,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 3. Authentication order (RADIUS / TACACS+)
            if "authentication-order" in line:
                if "radius" in line.lower() or "tacplus" in line.lower():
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

            # 4. SSH block & Protocol Version
            if re.search(r"\bssh\b", line, re.IGNORECASE):
                ssh_enabled = True
                evidence_map["management.ssh.enabled"] = evidence_builder.create(
                    field_path="management.ssh.enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            proto_match = re.search(r"protocol-version\s+v?(\d+);", line, re.IGNORECASE)
            if proto_match:
                ssh_version = int(proto_match.group(1))
                evidence_map["management.ssh.version"] = evidence_builder.create(
                    field_path="management.ssh.version",
                    value=ssh_version,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 5. Telnet detection (handles `telnet;`, `telnet {`, and set syntax)
            if re.search(r"\btelnet(?:\s*;|\s*\{|\s*$)", line, re.IGNORECASE):
                telnet_enabled = True
                evidence_map["management.telnet.enabled"] = evidence_builder.create(
                    field_path="management.telnet.enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=1.0,
                )

            # 6. Web management HTTPS
            if "web-management" in line.lower() or (context.is_in("web-management") and "https" in line.lower()):
                if "https" in line.lower():
                    https_server = True
                    evidence_map["management.https_server_enabled"] = evidence_builder.create(
                        field_path="management.https_server_enabled",
                        value=True,
                        source_file=filename,
                        line_start=line_num,
                        line_end=line_num,
                        raw_lines=[raw_line],
                        confidence=1.0,
                    )

            # 7. Syslog Host
            syslog_host_match = re.search(r"host\s+([^\s\{;]+)", line, re.IGNORECASE)
            if syslog_host_match and context.is_in("syslog"):
                syslog_enabled = True
                server_ip = syslog_host_match.group(1).strip()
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

            # 8. NTP Server
            ntp_match = re.search(r"server\s+([0-9a-zA-Z.-]+)", line, re.IGNORECASE)
            if ntp_match and (context.is_in("ntp") or "ntp" in line.lower() or not context.current):
                ntp_enabled = True
                server_ip = ntp_match.group(1).strip()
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
            vendor="Juniper",
            os_family="Junos",
            platform="Junos",
            hostname=hostname,
            os_version=os_version,
            management=ManagementSecurity(
                ssh=SSHConfig(
                    enabled=ssh_enabled,
                    version=ssh_version,
                ),
                telnet=TelnetConfig(
                    enabled=telnet_enabled
                ),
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
        )


juniper_parser = JuniperParser()
