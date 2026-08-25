# SentinelX — Phase 3: Normalization & Deterministic Compliance Engine
**SIH 2026 — Problem Statement ID**: SIH26155 (NTRO)

---

## 1. Overview & Core Purpose
Phase 3 delivers the deterministic compliance evaluation core of SentinelX.
- **Normalization Layer**: Converts heterogeneous configuration syntax (Cisco IOS, Juniper Junos, and proprietary formats) into a uniform, vendor-neutral schema (`NormalizedSecurityConfig`).
- **Deterministic Rule Engine**: Evaluates security controls against the normalized configuration using exact logical and mathematical operators (`eq`, `gte`, `lte`, `in`, `contains`).
- **Safety Boundary**: **LLMs are strictly prohibited from determining final PASS/FAIL compliance outcomes**. The LLM provides semantic hypothesis and explanation; the deterministic rule engine maintains authoritative compliance judgment.

---

## 2. Architecture & Pipeline Flow

```
[Ingested Configuration]
          │
          ▼
   [ParserService] ─── (Cisco / Juniper / Generic AST Parsers)
          │
          ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                     NormalizationAgent                      │
 │  * Standardizes parameters across vendor dialects           │
 │  * Populates NormalizedSecurityConfig                       │
 │  * Preserves 1:1 line-level evidence references             │
 └──────────────────────────────┬──────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                      ComplianceAgent                        │
 │  ┌───────────────────────────────────────────────────────┐  │
 │  │                  Deterministic ComplianceEngine       │  │
 │  │  * Evaluates CIS & NIST SP 800-53 security controls   │  │
 │  │  * Mathematical operators (>= 2 for SSHv2, eq False)  │  │
 │  │  * Traverses dotted paths (management.ssh.version)    │  │
 │  └───────────────────────────────────────────────────────┘  │
 │  * Calculates Compliance Score %                            │
 │  * Categorizes Findings (CRITICAL, HIGH, MEDIUM, LOW)       │
 │  * Attaches Line Evidence (EV-CIS-SSH-001)                  │
 └──────────────────────────────┬──────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │              Real-Time Telemetry & Findings UI              │
 │  * SSE Stream Updates (Live Events)                         │
 │  * Interactive Findings Table with Severity Badges          │
 │  * State Comparison: Current vs Expected Policy             │
 └─────────────────────────────────────────────────────────────┘
```

---

## 3. Verified Benchmark Results

### A. Cisco Synthetic Insecure Baseline (`synthetic_cisco_ios_router.cfg`)
- **Compliance Score**: **20.0%** (1 Passed, 4 Failed)
- **Non-Compliant Findings**:
  1. `CIS-SSH-001` (CRITICAL): SSH Version 1 configured (Expected `>= 2`, Current: `1`). Line: `ip ssh version 1`.
  2. `CIS-TELNET-002` (CRITICAL): Telnet management enabled (Expected `False`, Current: `True`). Line: `transport input telnet ssh`.
  3. `CIS-LOG-003` (HIGH): Centralized syslog destination absent (Expected `True`, Current: `False`).
  4. `CIS-AUTH-004` (HIGH): AAA Authentication disabled (Expected `True`, Current: `False`). Line: `no aaa new-model`.

### B. Juniper Synthetic Hardened Baseline (`synthetic_juniper_srx_firewall.cfg`)
- **Compliance Score**: **100.0%** (5 Passed, 0 Failed)
- **Outcomes**:
  - `CIS-SSH-001`: Passed (`protocol-version v2;`)
  - `CIS-TELNET-002`: Passed (Telnet absent / disabled)
  - `CIS-LOG-003`: Passed (`host 198.51.100.50 { any info; }`)
  - `CIS-AUTH-004`: Passed (`authentication-order [ password radius ];`)
  - `CIS-MGMT-005`: Passed (Session security enforced)

---

## 4. API Endpoints Added

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/v1/compliance/evaluate` | Executes full audit pipeline (Ingest -> Vendor ID -> Parse -> Normalize -> Evaluate) |
| `GET` | `/api/v1/compliance/rules` | Lists all active CIS and NIST compliance rules with metadata |
| `GET` | `/api/v1/compliance/findings/{audit_id}` | Retrieves persisted findings, score, and line evidence for an audit |

---

## 5. Verification & Test Metrics
- **Pytest Backend Suite**: **34 / 34 tests passed** (100% pass rate).
- **Next.js Production Build**: **Compiled successfully** with zero type errors.
