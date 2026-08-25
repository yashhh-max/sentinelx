# SentinelX — Phase 2: Configuration Ingestion & Deterministic AST Parsing
**SIH 2026 — Problem Statement ID**: SIH26155 (NTRO)

---

## 1. Overview & Objectives
Phase 2 establishes the end-to-end configuration ingestion and parsing layer for SentinelX. It takes heterogeneous network device configurations (Cisco IOS, Juniper Junos, and Unknown/Proprietary formats), performs cryptographic integrity hashing and pre-call credential sanitization, deterministically detects the hardware vendor without external LLM latency, and executes AST parsing to extract security parameters mapped to line-level audit evidence.

---

## 2. Ingestion & Pre-Call Sanitization Architecture

```
[Raw Configuration File]
         │
         ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                      IngestionAgent                         │
 │  * SHA-256 Checksum Calculation                             │
 │  * Line & Byte Counting                                     │
 │  * Integrity Validation                                     │
 │  * Credential Sanitization (Password, SNMP, Keys)           │
 └──────────────────────────────┬──────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                VendorIdentificationAgent                    │
 │  * Cisco IOS / IOS-XE Heuristics (Score: 0.99)              │
 │  * Juniper Junos Heuristics (Score: 0.99)                   │
 │  * Unknown Vendor Detection (Score: 0.42)                   │
 └──────────────────────────────┬──────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                       ParserService                         │
 │  ┌─────────────────┐ ┌──────────────────┐ ┌───────────────┐ │
 │  │   CiscoParser   │ │  JuniperParser   │ │ GenericParser │ │
 │  └────────┬────────┘ └────────┬─────────┘ └───────┬───────┘ │
 └───────────┼───────────────────┼───────────────────┼─────────┘
             ▼                   ▼                   ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                 NormalizedSecurityConfig                    │
 │  * Vendor-neutral parameter tree                            │
 │  * 1-Indexed Line Evidence Map (line_start, line_end)       │
 │  * UnknownPatternCase Candidates (set xyz-timeout 900)      │
 └─────────────────────────────────────────────────────────────┘
```

### Credential Redaction Guarantee
Sensitive secrets (e.g. Cisco Type-7 hashes, enable passwords, SNMP community strings, root passwords) are masked into `[REDACTED_SECRET]` and `[REDACTED_BY_SENTINELX]` prior to any downstream reasoning calls, ensuring network credentials never leave the security perimeter. Line numbers remain strictly 1:1 aligned with the source configuration.

---

## 3. Parsers & Extracted Security Parameters

### A. CiscoParser (`backend/app/parsers/cisco_parser.py`)
- **Supported Syntaxes**: Cisco IOS, IOS-XE.
- **Extracted Fields**:
  - `hostname`
  - `os_version`
  - `management.ssh.enabled` (Boolean)
  - `management.ssh.version` (1 vs 2)
  - `management.ssh.timeout_seconds`
  - `management.ssh.max_auth_retries`
  - `management.telnet.enabled` (True if `transport input telnet` or `all`)
  - `management.http_server_enabled` & `https_server_enabled`
  - `authentication.aaa_enabled` (Checked via `aaa new-model`)
  - `authentication.password_encryption_enabled`
  - `logging.syslog_enabled` & `logging.timestamp_log_enabled`
  - `time_sync.ntp_enabled` & `time_sync.ntp_servers`
- **Line Evidence**: Every parameter is linked to its exact `line_start`, `line_end`, and `raw_lines`.

### B. JuniperParser (`backend/app/parsers/juniper_parser.py`)
- **Supported Syntaxes**: Juniper Junos SRX, EX, MX hierarchical block configurations.
- **Extracted Fields**:
  - Maps to the **identical normalized schema paths** as Cisco:
    - `management.ssh.version` (from `services { ssh { protocol-version v2; } }`)
    - `management.telnet.enabled` (Disabled by default)
    - `authentication.aaa_enabled` (from `authentication-order [ ... radius ... ]`)
    - `logging.syslog_enabled` & `logging.syslog_servers` (from `syslog { host ... }`)
    - `time_sync.ntp_enabled` & `time_sync.ntp_servers` (from `ntp { server ... }`)

### C. GenericParser (`backend/app/parsers/generic_parser.py`)
- **Fallback Engine**: Triggered when syntax does not match known Cisco/Juniper indicators.
- **Unknown Pattern Candidate Generation**: Unrecognized configuration directives (such as `set xyz-timeout 900`) are captured as `UnknownPatternCase` objects with candidate value `900`, confidence `0.25`, and candidate field set to `None` for subsequent human training loop resolution.

---

## 4. API Endpoints

1. `POST /api/v1/configs/ingest`:
   - Accepts JSON payload (`content`, `filename`, `audit_id`).
   - Executes Ingestion -> Vendor ID -> Parser Selection -> Parsing.
   - Emits real-time SSE workflow events.
   - Returns structured `ConfigIngestResponse`.
2. `POST /api/v1/configs/upload`:
   - Multipart file upload handling `.cfg`, `.txt`, `.conf` files.
3. `GET /api/v1/configs/{audit_file_id}`:
   - Retrieves parsed configuration, normalized parameters, line evidence, and unknown pattern candidates.
4. `GET /api/v1/configs/samples` & `GET /api/v1/configs/samples/{sample_id}/content`:
   - Returns metadata and raw content for 1-click synthetic benchmark evaluation.

---

## 5. Verification & Test Metrics
- **Pytest Suite**: **26 / 26 tests passed** (100% pass rate).
- **Next.js Production Build**: **Passed** with zero type errors.
- **Deterministic Latency**: Ingestion and AST parsing completed in `< 50ms` per configuration without external LLM roundtrips.
