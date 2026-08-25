# SentinelX Tamper-Evident Cryptographic Audit Trail
## Blockchain-Inspired Immutability for Network Compliance

## 1. Threat Model & Purpose
In high-security enterprise and defense networks (such as NTRO infrastructure), rogue actors or disgruntled administrators might attempt to retroactively alter compliance records, delete high-risk audit findings, or forge vendor remediation sign-offs.

SentinelX prevents post-audit tampering by sealing every agent state transition into an immutable SHA-256 hash chain.

## 2. Canonical Block Structure
Each block consists of:
- `block_index`: Sequential integer (1-indexed).
- `audit_id`: Audit UUID.
- `stage_name`: Stage name (`ingestion`, `vendor_id`, `ast_parsing`, `normalization`, `compliance`, `risk`, `verifier`, `remediation`).
- `agent_name`: Name of executing agent.
- `stage_payload_hash`: SHA-256 of the JSON output payload.
- `previous_block_hash`: SHA-256 of the prior block (or 64 zeros for Genesis).
- `block_hash`: `SHA-256(previous_block_hash + stage_payload_hash + timestamp + agent_name)`.
- `timestamp`: UTC ISO-8601 timestamp.
- `agent_signature`: Cryptographic signature identity.

## 3. Verification Protocol
The verification algorithm:
1. Validates `block[0].previous_block_hash == GENESIS_HASH`.
2. Validates `block[i].previous_block_hash == block[i-1].block_hash` for all $i > 0$.
3. Recomputes `SHA-256(prev_hash + payload_hash + timestamp + agent_name)` for every block and matches against `block.block_hash`.
4. If any single character was altered in history, verification fails and flags the exact block index of the compromise.
