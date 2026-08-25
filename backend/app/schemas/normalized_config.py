"""
Normalized Security Configuration Schema and Unknown Pattern Representations.
Vendor-neutral representation of network security settings across Cisco, Juniper, and Unknown vendors.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ParsedLineEvidence(BaseModel):
    """Line-level evidence link for extracted configuration blocks."""
    field_path: str
    value: Any
    source_file: str
    line_start: int
    line_end: int
    raw_lines: List[str]
    confidence: float = 1.0


class UnknownPatternCase(BaseModel):
    """
    Representation of an unrecognized configuration command syntax.
    Passed to human training loop / adaptive knowledge memory.
    """
    raw_command: str
    line_number: int
    source_file: str = "config.cfg"
    candidate_field: Optional[str] = None
    candidate_value: Any = None
    confidence: float = 0.25
    context_domain: str = "management"
    suggested_meanings: List[str] = Field(
        default_factory=lambda: [
            "Session Timeout",
            "Authentication",
            "Logging",
            "Encryption",
            "Access Control",
            "Other"
        ]
    )


class SSHConfig(BaseModel):
    enabled: bool = False
    version: Optional[int] = None
    ciphers: List[str] = Field(default_factory=list)
    timeout_seconds: Optional[int] = None
    max_auth_retries: Optional[int] = None


class TelnetConfig(BaseModel):
    enabled: bool = False


class ManagementSecurity(BaseModel):
    ssh: SSHConfig = Field(default_factory=SSHConfig)
    telnet: TelnetConfig = Field(default_factory=TelnetConfig)
    session_timeout_seconds: Optional[int] = None
    http_server_enabled: bool = False
    https_server_enabled: bool = False
    banner_login_configured: bool = False


class AuthenticationSecurity(BaseModel):
    aaa_enabled: bool = False
    radius_servers: List[str] = Field(default_factory=list)
    tacacs_servers: List[str] = Field(default_factory=list)
    password_encryption_enabled: bool = False
    minimum_password_length: Optional[int] = None


class LoggingSecurity(BaseModel):
    syslog_enabled: bool = False
    syslog_servers: List[str] = Field(default_factory=list)
    logging_level: Optional[str] = None
    timestamp_log_enabled: bool = False


class TimeSyncSecurity(BaseModel):
    ntp_enabled: bool = False
    ntp_servers: List[str] = Field(default_factory=list)
    ntp_authenticated: bool = False


class NetworkServicesSecurity(BaseModel):
    snmp_enabled: bool = False
    snmp_version: Optional[str] = None
    cdp_enabled: bool = True
    lldp_enabled: bool = False


class EncryptionSecurity(BaseModel):
    crypto_keys_configured: bool = False
    tls_version: Optional[str] = None


class AccessControlSecurity(BaseModel):
    acls_configured: bool = False
    management_acl_applied: bool = False


class NormalizedSecurityConfig(BaseModel):
    """Root vendor-neutral security configuration schema."""
    vendor: str = "unknown"
    hostname: Optional[str] = None
    os_family: Optional[str] = None
    os_version: Optional[str] = None
    device_type: str = "router"
    
    management: ManagementSecurity = Field(default_factory=ManagementSecurity)
    authentication: AuthenticationSecurity = Field(default_factory=AuthenticationSecurity)
    logging: LoggingSecurity = Field(default_factory=LoggingSecurity)
    time_sync: TimeSyncSecurity = Field(default_factory=TimeSyncSecurity)
    network_services: NetworkServicesSecurity = Field(default_factory=NetworkServicesSecurity)
    encryption: EncryptionSecurity = Field(default_factory=EncryptionSecurity)
    access_control: AccessControlSecurity = Field(default_factory=AccessControlSecurity)
    
    # Line-level evidence map
    evidence_map: Dict[str, ParsedLineEvidence] = Field(
        default_factory=dict,
        description="Map of field_path to line-level evidence references"
    )
    
    # Unknown patterns captured for human training loop
    unknown_patterns: List[UnknownPatternCase] = Field(
        default_factory=list,
        description="Unrecognized syntax patterns for adaptive knowledge learning"
    )
