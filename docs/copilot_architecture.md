# SentinelX Copilot Architecture

## Natural-Language Cybersecurity Control Plane

**SentinelX Copilot** is a production-grade natural-language security interface powered by **NVIDIA Nemotron 3 Ultra** (`nvidia/nemotron-3-ultra-550b-a55b`) with an offline deterministic fallback engine. It serves as an authoritative control and query plane on top of SentinelX's multi-agent compliance runtime.

---

## 1. System Topology & Data Flow

```
                      ┌─────────────────────────────────────────┐
                      │             SecOps Administrator         │
                      └────────────────────┬────────────────────┘
                                           │ Natural-Language Query
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │         SentinelX Copilot Gateway       │
                      │    - Prompt Sanitization & Injection     │
                      │    - Session Memory & Entity Scoping     │
                      │    - RBAC Authorization Check            │
                      └────────────────────┬────────────────────┘
                                           │
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │          Intent Classifier              │
                      │  (VERIFY_INTEGRITY, READ_FINDINGS, etc) │
                      └────────────────────┬────────────────────┘
                                           │
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │              Tool Router                │
                      │   - Allowlist Enforcer                  │
                      │   - Loop Detector & Rate Limiter        │
                      └────────────┬───────────────┬────────────┘
                                   │               │
            ┌──────────────────────▼───┐       ┌───▼─────────────────────┐
            │   18 Read-Only Tools     │       │   4 Safe Action Tools   │
            │   - search_audits()      │       │   - simulate_remediation│
            │   - get_finding()        │       │   - validate_remediation│
            │   - verify_audit_chain() │       │   - request_approval()  │
            │   - get_learned_mappings │       │   - generate_report()   │
            └──────────────┬───────────┘       └───┬─────────────────────┘
                           │                       │
                           └───────────────┬───────┘
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │       Deterministic Grounding Layer     │
                      │   - SQLAlchemy 2.0 Async / SQLite       │
                      │   - SHA-256 Cryptographic Hash Ledger   │
                      │   - Rule Base & Evidence Store          │
                      └────────────────────┬────────────────────┘
                                           │ Structured Telemetry
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │         NVIDIA Nemotron 3 Ultra         │
                      │     (Zero-hallucination synthesis)      │
                      └────────────────────┬────────────────────┘
                                           │
                                           ▼
                      ┌─────────────────────────────────────────┐
                      │        Evidence-Backed Response         │
                      │   - Confidence Rating (HIGH/MEDIUM)     │
                      │   - Exact Line Citations (file:L#)      │
                      │   - Interactive Remediation Actions     │
                      └─────────────────────────────────────────┘
```

---

## 2. Core Architectural Principles

### I. The Model is NOT the Source of Truth
Nemotron is solely the natural language reasoning and synthesis layer. The authoritative sources of truth are:
1. **The Database & Normalized State**: Extracted vendor configurations, interface IP bindings, AAA configurations.
2. **Deterministic Compliance Engine**: Mathematical rule evaluation (CIS/NIST).
3. **Adversarial Verifier Engine**: Autonomous counter-hypothesis verification.
4. **Cryptographic Ledger**: Tamper-evident SHA-256 block hash chain.

If data does not exist in SentinelX records, the Copilot answers:
> *"I don't have sufficient SentinelX evidence to answer that."*

### II. Non-Destructive Operation & Separation of Privilege
The Copilot has **zero permission** to execute destructive shell, router CLI, or database mutating operations. All remediation actions strictly follow the 5-stage lifecycle:
$$\text{AI Proposes} \longrightarrow \text{Deterministic Validation} \longrightarrow \text{Adversarial Verification} \longrightarrow \text{Human Approval} \longrightarrow \text{Controlled Dispatch}$$

### III. Session Scoping & Memory
The Copilot maintains conversation memory across multi-turn investigations. If an administrator asks:
1. *"Why is Router-17 non-compliant?"*
2. *"Show me the remediation plan."*

The second turn seamlessly resolves `Router-17`'s finding from the active conversation context without hallucination.
