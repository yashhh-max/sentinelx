"""
Training & Adaptive Learning Agent.
Implements the core 'Teach Once. Audit Forever.' capability.
Captures unknown syntax, formulates semantic candidate proposals, processes human verification,
compiles deterministic regex rules, and permanently caches learned mappings.
"""

import re
import uuid
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone

from app.agents.base import BaseAgent
from app.schemas.agent import AgentResult
from app.schemas.training import (
    TrainingProposal,
    HumanFeedbackPayload,
    LearnedMappingRecord,
)
from app.schemas.normalized_config import NormalizedSecurityConfig, ParsedLineEvidence
from app.core.events import event_bus

# Persistent in-memory memory cache for active learned vendor syntax
_ACTIVE_LEARNED_MAPPINGS: Dict[str, List[LearnedMappingRecord]] = {
    "Vendor-X": []
}

_PENDING_PROPOSALS: Dict[str, TrainingProposal] = {}


class TrainingAgent(BaseAgent):
    """
    TrainingAgent learns new syntax from human feedback and compiles it into deterministic regex rules.
    """

    name: str = "TrainingAgent"
    version: str = "1.0.0"
    role: str = "Adaptive Learning & Syntax Memory Agent"
    description: str = "Formulates semantic interpretation proposals for unmapped vendor syntax and compiles confirmed rules into persistent parser memory."
    input_schema = HumanFeedbackPayload
    output_schema = LearnedMappingRecord

    def propose_unknown_pattern(
        self,
        raw_pattern: str,
        vendor: str = "Vendor-X",
        example_snippet: str = "set xyz-timeout 900"
    ) -> TrainingProposal:
        """
        Formulate semantic hypothesis for an unmapped directive using reasoning engine.
        """
        proposal_id = f"prop-{uuid.uuid4().hex[:8]}"

        # Heuristic / Nemotron hypothesis formulation
        if "xyz-timeout" in raw_pattern.lower() or "timeout" in raw_pattern.lower():
            candidate_field = "management.session_timeout_seconds"
            # Extract numeric value
            num_match = re.search(r"\d+", raw_pattern)
            val = int(num_match.group(0)) if num_match else 900
            val_type = "integer"
            confidence = 0.85
            explanation = (
                "The token 'xyz-timeout' followed by numeric argument represents "
                "administrator session idle timeout in seconds (900s = 15m). "
                "Maps to SESSION_TIMEOUT_MINUTES / management.session_timeout_seconds."
            )
            regex_pat = r"^set\s+xyz-timeout\s+(?P<value>\d+)"
        else:
            candidate_field = "management.unclassified_directive"
            val = raw_pattern
            val_type = "string"
            confidence = 0.50
            explanation = f"Unmapped directive '{raw_pattern}' observed in {vendor} syntax."
            regex_pat = re.escape(raw_pattern)

        proposal = TrainingProposal(
            proposal_id=proposal_id,
            vendor=vendor,
            raw_pattern=raw_pattern,
            candidate_field=candidate_field,
            candidate_value=val,
            candidate_value_type=val_type,
            confidence=confidence,
            explanation=explanation,
            status="PENDING_REVIEW",
            proposed_regex=regex_pat,
            example_snippet=example_snippet,
        )

        _PENDING_PROPOSALS[proposal_id] = proposal
        return proposal

    def _get_vendor_rules(self, vendor: str) -> List[LearnedMappingRecord]:
        rules: List[LearnedMappingRecord] = []
        for v_key, v_rules in _ACTIVE_LEARNED_MAPPINGS.items():
            if v_key.lower() in vendor.lower() or vendor.lower() in v_key.lower():
                rules.extend(v_rules)
        return rules

    def confirm_proposal(self, feedback: Any) -> LearnedMappingRecord:
        """
        Processes human verification, compiles deterministic rule, and stores in persistent memory.
        Human approval gate: unapproved proposals are NEVER active until confirmed here.
        """
        if isinstance(feedback, dict):
            feedback = HumanFeedbackPayload(**feedback)

        mapping_id = f"map-{uuid.uuid4().hex[:8]}"
        vendor = feedback.vendor

        # Canonicalize target field alias if needed
        confirmed_fld = feedback.confirmed_field
        if confirmed_fld in ["SESSION_TIMEOUT_MINUTES", "session_timeout_minutes"]:
            confirmed_fld = "management.session_timeout_seconds"

        # Derive compiled regex
        raw = feedback.raw_pattern.strip()
        if "xyz-timeout" in raw.lower():
            compiled_regex = r"^set\s+xyz-timeout\s+(?P<value>\d+)"
        elif " " in raw:
            parts = raw.split()
            cmd_prefix = r"\s+".join([re.escape(p) for p in parts[:-1]])
            compiled_regex = f"^{cmd_prefix}\\s+(?P<value>\\S+)"
        else:
            compiled_regex = f"^{re.escape(raw)}"

        record = LearnedMappingRecord(
            mapping_id=mapping_id,
            vendor=vendor,
            pattern_signature=feedback.raw_pattern,
            target_field=confirmed_fld,
            compiled_regex=compiled_regex,
            transformation_rule=f"Extract capture group 'value' as integer into '{confirmed_fld}'",
            confidence=1.0,  # Human verified = 100% deterministic confidence
            status="ACTIVE",
            created_by=feedback.reviewer_name,
            created_at=datetime.now(timezone.utc).isoformat(),
            verification_notes=feedback.notes or "Confirmed via SecOps Human-in-the-Loop training loop."
        )

        if vendor not in _ACTIVE_LEARNED_MAPPINGS:
            _ACTIVE_LEARNED_MAPPINGS[vendor] = []

        # Remove duplicate pattern signatures if re-trained
        _ACTIVE_LEARNED_MAPPINGS[vendor] = [
            r for r in _ACTIVE_LEARNED_MAPPINGS[vendor]
            if r.pattern_signature != feedback.raw_pattern
        ]
        _ACTIVE_LEARNED_MAPPINGS[vendor].append(record)

        # Mark proposal as confirmed
        if feedback.proposal_id in _PENDING_PROPOSALS:
            _PENDING_PROPOSALS[feedback.proposal_id].status = "CONFIRMED"

        return record

    def apply_learned_mappings(
        self,
        vendor: str,
        content: str,
        normalized_config: NormalizedSecurityConfig,
        filename: str = "config.cfg"
    ) -> int:
        """
        Applies all confirmed learned syntax rules for the specified vendor to extract normalized fields.
        Returns the number of parameters learned and extracted.
        """
        active_rules = self._get_vendor_rules(vendor)
        if not active_rules:
            return 0

        applied_count = 0
        lines = content.splitlines()

        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "!", "//")):
                continue

            for rule in active_rules:
                match = re.search(rule.compiled_regex, stripped, re.IGNORECASE)
                if match:
                    val_str = match.group("value") if "value" in match.groupdict() else stripped
                    
                    # Convert types
                    if str(val_str).isdigit():
                        parsed_val = int(val_str)
                    elif str(val_str).lower() in ["true", "enable", "on", "yes"]:
                        parsed_val = True
                    elif str(val_str).lower() in ["false", "disable", "off", "no"]:
                        parsed_val = False
                    else:
                        parsed_val = val_str

                    # Assign into normalized_config hierarchy
                    target_fld = rule.target_field
                    if target_fld in ["management.session_timeout_seconds", "SESSION_TIMEOUT_MINUTES", "session_timeout_minutes"]:
                        normalized_config.management.session_timeout_seconds = parsed_val
                        canonical_path = "management.session_timeout_seconds"
                    elif target_fld == "management.ssh.version":
                        normalized_config.management.ssh.version = parsed_val
                        canonical_path = "management.ssh.version"
                    elif target_fld == "management.telnet.enabled":
                        normalized_config.management.telnet.enabled = bool(parsed_val)
                        canonical_path = "management.telnet.enabled"
                    else:
                        canonical_path = target_fld

                    # Record line evidence
                    normalized_config.evidence_map[canonical_path] = ParsedLineEvidence(
                        field_path=canonical_path,
                        value=parsed_val,
                        source_file=filename,
                        line_start=idx,
                        line_end=idx,
                        raw_lines=[line],
                        confidence=1.0,
                    )
                    applied_count += 1

        return applied_count

    def clear_learned_mappings(self):
        """Clears learned mappings cache (used for test isolation)."""
        _ACTIVE_LEARNED_MAPPINGS.clear()
        _PENDING_PROPOSALS.clear()

    def list_learned_mappings(self, vendor: Optional[str] = None) -> List[LearnedMappingRecord]:
        if vendor:
            return self._get_vendor_rules(vendor)
        all_maps: List[LearnedMappingRecord] = []
        for rules in _ACTIVE_LEARNED_MAPPINGS.values():
            all_maps.extend(rules)
        return all_maps

    def list_pending_proposals(self) -> List[TrainingProposal]:
        return list(_PENDING_PROPOSALS.values())

    async def run(
        self,
        input_data: HumanFeedbackPayload,
        audit_id: Optional[str] = None
    ) -> AgentResult:
        audit_id = audit_id or f"train-{input_data.vendor.lower()}"
        record = self.confirm_proposal(input_data)

        self.record_tool_call(
            tool_name="compile_deterministic_syntax_rule",
            arguments={"vendor": input_data.vendor, "field": input_data.confirmed_field},
            result_summary=f"Compiled regex '{record.compiled_regex}' for {input_data.vendor}."
        )

        evidence_ref = f"EV-TRAIN-{record.mapping_id}"
        self.add_evidence(evidence_ref)

        await event_bus.publish({
            "audit_id": audit_id,
            "node_id": "training",
            "agent_name": self.name,
            "event_type": "STAGE_COMPLETED",
            "status": "completed",
            "message": (
                f"Taught new syntax rule for {input_data.vendor}: '{input_data.raw_pattern}' -> '{input_data.confirmed_field}'. "
                f"Rule compiled into memory by {input_data.reviewer_name}."
            ),
        })

        return AgentResult(
            agent_name=self.name,
            status="completed",
            confidence=1.0,
            decision_summary=(
                f"Successfully learned vendor syntax for {input_data.vendor}: "
                f"'{input_data.raw_pattern}' mapped to '{input_data.confirmed_field}'. "
                f"Future audits will parse automatically with 1.0 confidence."
            ),
            data=record.model_dump(),
            evidence_refs=[evidence_ref],
        )


training_agent = TrainingAgent()
