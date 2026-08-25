"""
Compliance Rule Loader.
Loads, validates, and indexes official CIS and NIST compliance rules from disk/repository.
"""

import os
import json
import logging
from typing import Dict, List, Optional
from app.compliance.models import RuleDefinition

logger = logging.getLogger(__name__)


class RuleLoader:
    """Loads and caches compliance rules across supported security frameworks."""

    def __init__(self):
        self._rules: Dict[str, RuleDefinition] = {}
        self._framework_index: Dict[str, List[str]] = {}
        self._load_rules()

    def _get_rule_file_paths(self) -> List[str]:
        """Resolve candidate filesystem paths for compliance rule JSON files."""
        possible_dirs = [
            os.path.join("data", "rules"),
            os.path.join("..", "data", "rules"),
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "data", "rules"),
        ]
        
        found_files: List[str] = []
        for d in possible_dirs:
            if os.path.exists(d):
                for fname in os.listdir(d):
                    if fname.endswith(".json"):
                        found_files.append(os.path.join(d, fname))
                if found_files:
                    break
        return found_files

    def _load_rules(self) -> None:
        """Parse all rule JSON files into memory."""
        rule_files = self._get_rule_file_paths()

        if not rule_files:
            logger.warning("No rule files found on disk; loading embedded baseline rules.")
            self._load_embedded_fallback_rules()
            return

        for filepath in rule_files:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    raw_data = json.load(f)
                    if isinstance(raw_data, list):
                        for rule_dict in raw_data:
                            rule = RuleDefinition(**rule_dict)
                            self._rules[rule.rule_id] = rule

                            fw = rule.framework.upper()
                            if fw not in self._framework_index:
                                self._framework_index[fw] = []
                            if rule.rule_id not in self._framework_index[fw]:
                                self._framework_index[fw].append(rule.rule_id)
            except Exception as e:
                logger.error(f"Failed to parse rule file {filepath}: {str(e)}")

        logger.info(f"Loaded {len(self._rules)} compliance rules across {len(self._framework_index)} frameworks.")

    def _load_embedded_fallback_rules(self) -> None:
        """Embedded fallback rules in case external data files are missing."""
        fallback = [
            RuleDefinition(
                rule_id="CIS-SSH-001",
                framework="CIS",
                title="Ensure SSH Protocol Version 2 is Configured",
                description="SSH v1 has known cryptographic weaknesses. SSH v2 must be enforced.",
                field_path="management.ssh.version",
                operator="gte",
                expected_value=2,
                severity="CRITICAL",
                reference_url="https://www.cisecurity.org/benchmark/cisco_ios",
                remediation_template="Enforce SSH version 2: ip ssh version 2"
            ),
            RuleDefinition(
                rule_id="CIS-TELNET-002",
                framework="CIS",
                title="Ensure Telnet Service is Disabled",
                description="Telnet transmits credentials in plaintext. Telnet must be disabled.",
                field_path="management.telnet.enabled",
                operator="eq",
                expected_value=False,
                severity="CRITICAL",
                reference_url="https://www.cisecurity.org/benchmark/cisco_ios",
                remediation_template="Disable telnet: transport input ssh"
            ),
            RuleDefinition(
                rule_id="CIS-LOG-003",
                framework="CIS",
                title="Ensure Centralized Syslog Logging is Enabled",
                description="System events must be forwarded to centralized syslog server.",
                field_path="logging.syslog_enabled",
                operator="eq",
                expected_value=True,
                severity="HIGH",
                reference_url="https://www.cisecurity.org/benchmark/cisco_ios",
                remediation_template="Configure logging server: logging host 198.51.100.50"
            ),
            RuleDefinition(
                rule_id="CIS-AUTH-004",
                framework="CIS",
                title="Ensure AAA Authentication is Enabled",
                description="AAA services must be globally active.",
                field_path="authentication.aaa_enabled",
                operator="eq",
                expected_value=True,
                severity="HIGH",
                reference_url="https://www.cisecurity.org/benchmark/cisco_ios",
                remediation_template="Enable AAA: aaa new-model"
            ),
        ]
        for r in fallback:
            self._rules[r.rule_id] = r
            fw = r.framework.upper()
            if fw not in self._framework_index:
                self._framework_index[fw] = []
            self._framework_index[fw].append(r.rule_id)

    def get_rule(self, rule_id: str) -> Optional[RuleDefinition]:
        return self._rules.get(rule_id)

    def get_rules_by_framework(self, framework: str = "ALL") -> List[RuleDefinition]:
        fw = framework.upper()
        if fw == "ALL":
            return list(self._rules.values())
        rule_ids = self._framework_index.get(fw, [])
        return [self._rules[rid] for rid in rule_ids if rid in self._rules]

    def get_all_rules(self) -> List[RuleDefinition]:
        """Returns all loaded compliance rules."""
        return list(self._rules.values())


# Global singleton instance
rule_loader = RuleLoader()


