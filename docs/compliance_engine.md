# SentinelX Deterministic Compliance Engine

## 1. Safety & Determinism Guarantee
In critical security compliance audits, non-deterministic AI models must never be the single point of failure for determining policy compliance.
SentinelX enforces a strict safety division:
- **LLM / NVIDIA Nemotron**: Semantic parsing, unfamiliar command classification, adversarial hypothesis, remediation plan generation, and executive explanations.
- **Deterministic Compliance Engine**: Authoritative PASS/FAIL evaluation based strictly on mathematical and logical operators applied to normalized fields.

## 2. Rule Schema Specification
```json
{
  "rule_id": "CIS-SSH-001",
  "framework": "CIS",
  "title": "Ensure SSH Protocol Version 2 is Configured",
  "description": "SSH v1 has known cryptographic weaknesses. SSH v2 must be enforced.",
  "field_path": "management.ssh.version",
  "operator": "gte",
  "expected_value": 2,
  "severity": "CRITICAL",
  "reference_url": "https://www.cisecurity.org/benchmark/cisco_ios",
  "remediation_template": "ip ssh version 2"
}
```

## 3. Supported Operators
- `eq` (Equal): Exact match on boolean, integer, or string.
- `neq` (Not Equal): Inequality match.
- `gte` / `gt` (Greater than or equal / Greater than): Numeric threshold checks.
- `lte` / `lt` (Less than or equal / Less than): Numeric upper bound checks (e.g. session timeouts `<= 900`).
- `in` / `not_in`: List membership evaluation.
- `contains`: Substring or array element containment.
- `regex`: Pattern matching on complex identifiers.

## 4. Evidence Traceability
Every evaluated finding retains:
- `field_path`: e.g. `management.ssh.version`
- `current_value`: The actual value extracted from the configuration AST
- `expected_value`: Target policy constraint
- `source_file`: Original configuration filename
- `line_start` & `line_end`: 1-indexed line numbers
- `raw_evidence`: Exact text snippet from the configuration
- `evidence_ref`: Unique tamper-evident reference identifier (`EV-CIS-SSH-001`)
