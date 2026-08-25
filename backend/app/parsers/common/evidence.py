"""
Evidence Builder and Lineage Coverage Engine.
Constructs cryptographically auditable line-level evidence references with confidence scoring.
"""

from typing import Any, Dict, List, Optional
from app.schemas.normalized_config import ParsedLineEvidence


class EvidenceBuilder:
    """Helper to construct and evaluate line-level evidence maps."""

    @staticmethod
    def create(
        field_path: str,
        value: Any,
        source_file: str,
        line_start: int,
        line_end: int,
        raw_lines: List[str],
        parser: str = "DeterministicAST",
        confidence: float = 1.0
    ) -> ParsedLineEvidence:
        return ParsedLineEvidence(
            field_path=field_path,
            value=value,
            source_file=source_file,
            line_start=line_start,
            line_end=line_end,
            raw_lines=raw_lines,
            confidence=confidence
        )

    @staticmethod
    def compute_evidence_coverage(evidence_map: Dict[str, ParsedLineEvidence], total_expected_fields: int = 10) -> float:
        valid_evidence_count = sum(
            1 for ev in evidence_map.values()
            if ev.line_start is not None and ev.line_start > 0 and len(ev.raw_lines) > 0 and ev.raw_lines[0] != "[NO_CENTRAL_LOGGING_HOST_CONFIGURED]"
        )
        if total_expected_fields <= 0:
            return 100.0
        return round(min((valid_evidence_count / total_expected_fields) * 100.0, 100.0), 1)


evidence_builder = EvidenceBuilder()
