# SentinelX Adaptive Learning Engine
## "Teach Once. Audit Forever."

## 1. The Core Problem
Legacy static network auditors fail when confronted with proprietary or emerging network hardware. If a vendor writes `set xyz-timeout 900` instead of `ip ssh time-out 900`, traditional tools either crash, ignore the parameter, or require a vendor patch.
Pure LLM auditors hallucinate values and non-deterministically alter compliance results on every run.

## 2. The SentinelX Solution
SentinelX merges AI semantic reasoning with deterministic compiler synthesis:
- **LLM Reasoning**: Used once to interpret unfamiliar semantics.
- **Deterministic Compiler**: Synthesizes regular expression extraction rules.
- **Persistent Database**: Rules are permanently remembered in `learned_mappings`.
- **Author Attribution**: Every learned rule records who taught it, when, and the original example line.

## 3. Database Schema (`LearnedMapping`)
- `mapping_id`: Unique identifier (UUID).
- `vendor`: Hardware vendor string (e.g. `Vendor-X`).
- `pattern_signature`: Verbatim syntax example (e.g. `set xyz-timeout 900`).
- `target_field`: Target normalized parameter path (`management.session_timeout_seconds`).
- `compiled_regex`: Generated deterministic regex pattern (`^set\s+xyz-timeout\s+(?P<value>\d+)`).
- `confidence`: `1.0` (Deterministic once authorized by human).
- `created_by`: Name or ID of SecOps reviewer.
- `created_at`: ISO-8601 UTC timestamp.
- `verification_notes`: Rationale recorded by the operator.
