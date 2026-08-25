"""
Controlled Cisco CLI Alias and Syntax Variant Registry.
Maps legacy, abbreviated, and platform-specific (IOS, IOS-XE, NX-OS) directives to canonical AST tokens.
"""

from typing import Dict, Any
from pydantic import BaseModel


class AliasDefinition(BaseModel):
    """Specification of a verified vendor CLI command alias."""
    source_pattern: str
    canonical_command: str
    platform: str
    confidence: float
    description: str


CISCO_ALIAS_REGISTRY: Dict[str, AliasDefinition] = {
    "feature_aaa": AliasDefinition(
        source_pattern=r"^feature\s+aaa",
        canonical_command="aaa new-model",
        platform="Cisco NX-OS",
        confidence=0.98,
        description="NX-OS feature activation for AAA infrastructure"
    ),
    "feature_ssh": AliasDefinition(
        source_pattern=r"^feature\s+ssh",
        canonical_command="ip ssh version 2",
        platform="Cisco NX-OS",
        confidence=0.98,
        description="NX-OS feature activation for SSH daemon"
    ),
    "nxos_ssh_version": AliasDefinition(
        source_pattern=r"^ssh\s+server\s+version\s+(\d+)",
        canonical_command="ip ssh version \\1",
        platform="Cisco NX-OS",
        confidence=0.99,
        description="NX-OS SSH server protocol version enforcement"
    ),
    "legacy_logging_host": AliasDefinition(
        source_pattern=r"^logging\s+(\d+\.\d+\.\d+\.\d+)",
        canonical_command="logging host \\1",
        platform="Cisco IOS Legacy",
        confidence=0.95,
        description="Legacy IOS syntax omitting host keyword"
    ),
    "abbreviated_transport": AliasDefinition(
        source_pattern=r"^transport\s+in(?:p|put)?\s+(.*)",
        canonical_command="transport input \\1",
        platform="Cisco IOS/IOS-XE",
        confidence=0.99,
        description="Abbreviated line vty transport input"
    ),
    "abbreviated_exec_timeout": AliasDefinition(
        source_pattern=r"^exec-to(?:meout)?\s+(\d+)(?:\s+(\d+))?",
        canonical_command="exec-timeout \\1 \\2",
        platform="Cisco IOS/IOS-XE",
        confidence=0.99,
        description="Abbreviated exec-timeout command"
    ),
}
