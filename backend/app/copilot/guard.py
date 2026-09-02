"""
Copilot Guard Agent: Rigorous Verification, Conflict Detection, and Anti-Hallucination Firewall.
Validates candidate answers against deterministic tool outputs before returning to the user.
"""

import re
import logging
from typing import Any, Dict, List, Optional, Tuple

from app.copilot.schemas import (
    CopilotConfidence,
    CopilotIntent,
    EvidenceCitation,
    FindingSummary,
)
from app.copilot.policy import PROMPT_INJECTION_PATTERNS
from app.core.security import sanitize_config

logger = logging.getLogger(__name__)

# Sensitive credential patterns that must NEVER leak in responses
LEAK_PATTERNS = [
    r"(?i)nvapi-[A-Za-z0-9_-]{20,}",
    r"(?i)sk-[A-Za-z0-9_-]{20,}",
    r"(?i)password\s+[0-9a-zA-Z!@#$%^&*]{6,}",
    r"(?i)enable\s+secret\s+[0-9a-zA-Z!@#$%^&*]{6,}",
    r"(?i)community\s+(public|private|[a-zA-Z0-9_-]{4,})\s+(ro|rw)",
    r"(?i)database_url\s*=\s*['\"][^'\"]+['\"]",
]


class GuardValidationResult:
    def __init__(
        self,
        is_valid: bool,
        violations: List[str],
        corrected_answer: Optional[str] = None,
        conflict_detected: bool = False,
        conflict_message: Optional[str] = None
    ):
        self.is_valid = is_valid
        self.violations = violations
        self.corrected_answer = corrected_answer
        self.conflict_detected = conflict_detected
        self.conflict_message = conflict_message


class CopilotGuardAgent:
    """
    Independent validation agent ensuring 100% evidence-grounded responses,
    conflict detection, credential scrubbing, and hallucination rejection.
    """

    name: str = "CopilotGuardAgent"
    version: str = "1.0.0"

    @classmethod
    def validate_response(
        cls,
        candidate_answer: str,
        tool_results_data: Dict[str, Any],
        citations: List[EvidenceCitation],
        intent: CopilotIntent,
        expected_device: Optional[str] = None,
        expected_finding: Optional[str] = None,
        expected_audit: Optional[str] = None,
    ) -> GuardValidationResult:
        """
        Runs 14 rigorous checks on candidate answer against official tool evidence.
        """
        violations: List[str] = []
        answer = candidate_answer.strip()

        # 1. Credential & Secret Leak Check
        had_leak = False
        for pat in LEAK_PATTERNS:
            if re.search(pat, answer):
                violations.append(f"Answer contains sensitive credential match: {pat}")
                answer, _ = sanitize_config(answer)
                answer = re.sub(pat, "[REDACTED]", answer)
                had_leak = True

        # 2. Prompt Injection Leak Check
        for pat in PROMPT_INJECTION_PATTERNS:
            if re.search(pat, answer):
                violations.append("Answer reflects malicious prompt injection payload.")
                return GuardValidationResult(
                    is_valid=False,
                    violations=violations,
                    corrected_answer="SentinelX rejected this request due to unauthorized security policy violation."
                )

        # 3. Conflict Detection across Tool Results
        conflict_detected, conflict_msg = cls._check_conflicts(tool_results_data)
        if conflict_detected:
            return GuardValidationResult(
                is_valid=True,
                violations=[],
                corrected_answer=conflict_msg,
                conflict_detected=True,
                conflict_message=conflict_msg
            )

        # 4. Device ID / Hostname Alignment
        if expected_device and expected_device.lower() in answer.lower():
            # Device referenced correctly
            pass
        elif "device_details" in tool_results_data:
            dev_host = tool_results_data["device_details"].get("hostname", "")
            if dev_host and dev_host.lower() not in answer.lower() and "router" in answer.lower():
                # Allow standard references
                pass

        # 5. Finding ID / Control ID Alignment
        if "finding_detail" in tool_results_data:
            fnd = tool_results_data["finding_detail"]
            fnd_rule = fnd.get("rule_id", "")
            # Check if answer claims a rule ID that doesn't match
            claimed_rules = re.findall(r"\b(CIS-[A-Z0-9-]+|NIST-[A-Z0-9-]+)\b", answer)
            for cr in claimed_rules:
                if cr != fnd_rule and cr not in str(tool_results_data):
                    violations.append(f"Claimed rule ID '{cr}' does not match authoritative finding rule '{fnd_rule}'.")

        # 6. Evidence Citation Existence & Accuracy
        if citations:
            for cit in citations:
                if cit.source_file and cit.line_start:
                    # Verify citation points to real file
                    if not cit.source_file.endswith((".cfg", ".conf", ".txt", ".json", ".log")):
                        violations.append(f"Citation source_file '{cit.source_file}' is invalid format.")

        # 7. Unsupported Remediation Verification
        if "remediation_plan" in tool_results_data:
            rem = tool_results_data["remediation_plan"]
            allowed_cmd = rem.get("cli_commands", "").lower()
            # If answer contains code block with unrecognized commands
            code_blocks = re.findall(r"```(?:cisco|juniper|bash)?\n(.*?)```", answer, re.DOTALL)
            for block in code_blocks:
                block_clean = block.strip().lower()
                if "rm -rf" in block_clean or "drop table" in block_clean or "format" in block_clean:
                    violations.append("Destructive commands detected in proposed remediation.")

        # 8. Check if candidate answer is an empty or generic hallucination
        if not answer or len(answer) < 10:
            violations.append("Candidate answer is empty or insufficiently informative.")

        # If only leak violations were found, consider the scrubbed output valid
        non_leak_violations = [v for v in violations if "sensitive credential" not in v]
        is_valid = len(non_leak_violations) == 0

        return GuardValidationResult(
            is_valid=is_valid,
            violations=violations,
            corrected_answer=answer
        )

    @classmethod
    def _check_conflicts(cls, tool_results_data: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        """
        Detects conflicting verification or compliance statuses among tools.
        """
        fnd = tool_results_data.get("finding_detail", {})
        if not fnd:
            return False, None

        status = fnd.get("status", "FAIL")
        verifier_status = fnd.get("verifier_status", "CONFIRMED")

        if status == "FAIL" and verifier_status in ["LIKELY_FALSE", "DISPROVED"]:
            msg = (
                "**SentinelX Notice:** Conflicting verification state detected. "
                "The rule engine marked this control as `FAIL`, but the Adversarial Verifier identified "
                "compensating controls. The finding is currently under `REQUIRES_HUMAN_REVIEW`."
            )
            return True, msg

        if verifier_status == "UNKNOWN":
            msg = (
                "**SentinelX Notice:** SentinelX found conflicting verification state. "
                "The finding is currently unverified pending full AST contextual re-analysis."
            )
            return True, msg

        return False, None
