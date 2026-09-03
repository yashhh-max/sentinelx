"""
Generic Fallback Parser for Proprietary and Unknown Vendor Syntax.
Extracts basic structures and flags unrecognized commands as UnknownPatternCase candidates.
"""

import re
from typing import Dict, List, Optional
from app.parsers.base_parser import BaseConfigParser
from app.schemas.normalized_config import (
    NormalizedSecurityConfig,
    ParsedLineEvidence,
    UnknownPatternCase,
    ManagementSecurity,
    SSHConfig,
    TelnetConfig,
    AuthenticationSecurity,
    LoggingSecurity,
    TimeSyncSecurity,
)


class GenericParser(BaseConfigParser):
    """
    Fallback parser for proprietary or unseen network configurations.
    Captures unknown syntax patterns for the 'Teach Once. Audit Forever' learning loop.
    """

    vendor_name: str = "Unknown"
    platform_name: str = "GenericNOS"

    def can_parse(self, content: str) -> float:
        """Always acts as the baseline fallback parser."""
        return 0.40

    def parse(self, content: str, filename: str = "config.cfg") -> NormalizedSecurityConfig:
        """Parse unknown configuration syntax, creating UnknownPatternCase candidates."""
        lines = content.splitlines()
        evidence_map: Dict[str, ParsedLineEvidence] = {}
        unknown_patterns: List[UnknownPatternCase] = []

        hostname = "unknown-device"
        vendor_name = "Unknown Vendor"
        os_version = None

        ssh_enabled = False
        telnet_enabled = False
        syslog_enabled = False
        syslog_servers: List[str] = []

        for idx, raw_line in enumerate(lines):
            line_num = idx + 1
            line = raw_line.strip()

            if not line or line.startswith("//") or line.startswith("#") or line.startswith("!"):
                continue

            # Vendor-type extraction if present, or detect Vendor-X from signature
            vendor_match = re.search(r'vendor-type\s+"([^"]+)"', line, re.IGNORECASE)
            if vendor_match:
                vendor_name = vendor_match.group(1)
            elif "vendor-x" in filename.lower() or "vendorx" in filename.lower() or "vx-" in line.lower() or "xyz-timeout" in line.lower():
                vendor_name = "Vendor-X"

            # System Hostname (including device-name syntax)
            host_match = re.search(r'(?:hostname|host-name|system\s+hostname|device-name)\s+([^\s";]+)', line, re.IGNORECASE)
            if host_match:
                hostname = host_match.group(1)
                evidence_map["hostname"] = ParsedLineEvidence(
                    field_path="hostname",
                    value=hostname,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=0.85,
                )

            # SSH / Secure Shell indicator
            if ("ssh" in line.lower() or "secure-shell" in line.lower()) and not line.lower().startswith("no "):
                if "disable" not in line.lower() and "false" not in line.lower():
                    ssh_enabled = True
                    evidence_map["management.ssh.enabled"] = ParsedLineEvidence(
                        field_path="management.ssh.enabled",
                        value=True,
                        source_file=filename,
                        line_start=line_num,
                        line_end=line_num,
                        raw_lines=[raw_line],
                        confidence=0.75,
                    )

            # Telnet indicator
            if "telnet" in line.lower():
                if "enable legacy-telnet-daemon false" in line.lower() or "no telnet" in line.lower():
                    telnet_enabled = False
                elif "true" in line.lower() or "enable" in line.lower():
                    telnet_enabled = True

                evidence_map["management.telnet.enabled"] = ParsedLineEvidence(
                    field_path="management.telnet.enabled",
                    value=telnet_enabled,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=0.8,
                )

            # Syslog / audit target
            if "audit-target" in line.lower() or "syslog" in line.lower():
                syslog_enabled = True
                ip_match = re.search(r"(\d+\.\d+\.\d+\.\d+)", line)
                if ip_match:
                    syslog_servers.append(ip_match.group(1))

                evidence_map["logging.syslog_enabled"] = ParsedLineEvidence(
                    field_path="logging.syslog_enabled",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=0.8,
                )

            # Management source ACL
            if "management-source" in line.lower():
                evidence_map["access_control.management_acl_applied"] = ParsedLineEvidence(
                    field_path="access_control.management_acl_applied",
                    value=True,
                    source_file=filename,
                    line_start=line_num,
                    line_end=line_num,
                    raw_lines=[raw_line],
                    confidence=0.8,
                )

            # Detect Unknown / Proprietary Pattern:
            # e.g., 'set xyz-timeout 900' or commands with non-standard verbs
            unseen_match = re.search(r"^set\s+([A-Za-z0-9_-]+)\s+([^\s;]+)", line, re.IGNORECASE)
            if unseen_match:
                cmd_key = unseen_match.group(1)
                cmd_val_raw = unseen_match.group(2)

                # Skip known directives handled above
                if cmd_key.lower() in ["secure-shell", "management-source"]:
                    continue

                # Convert to integer if numeric
                val: Any = cmd_val_raw
                if cmd_val_raw.isdigit():
                    val = int(cmd_val_raw)

                # Check if this command matches any previously confirmed learned syntax rules
                from app.agents.training import training_agent
                active_rules = training_agent.list_learned_mappings(vendor_name)
                is_learned = False
                for r in active_rules:
                    if re.search(r.compiled_regex, line, re.IGNORECASE):
                        is_learned = True
                        break

                if not is_learned:
                    unknown_case = UnknownPatternCase(
                        raw_command=raw_line.strip(),
                        line_number=line_num,
                        source_file=filename,
                        candidate_field=None,  # Leave for human training loop
                        candidate_value=val,
                        confidence=0.25,
                        context_domain="management" if "timeout" in cmd_key.lower() else "network",
                        suggested_meanings=[
                            "SESSION_TIMEOUT_MINUTES",
                            "Session Timeout",
                            "Authentication",
                            "Logging",
                            "Encryption",
                            "Other"
                        ]
                    )
                    unknown_patterns.append(unknown_case)

        norm_obj = NormalizedSecurityConfig(
            vendor=vendor_name,
            hostname=hostname,
            os_family="ProprietaryNOS",
            os_version=os_version,
            device_type="switch",
            management=ManagementSecurity(
                ssh=SSHConfig(enabled=ssh_enabled),
                telnet=TelnetConfig(enabled=telnet_enabled),
            ),
            authentication=AuthenticationSecurity(),
            logging=LoggingSecurity(
                syslog_enabled=syslog_enabled,
                syslog_servers=syslog_servers,
            ),
            time_sync=TimeSyncSecurity(),
            evidence_map=evidence_map,
            unknown_patterns=unknown_patterns,
        )

        # Apply active learned rules from training agent memory
        from app.agents.training import training_agent
        training_agent.apply_learned_mappings(vendor_name, content, norm_obj, filename=filename)

        return norm_obj

