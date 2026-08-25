# SentinelX — Phase 7: Adaptive Learning & Human Training Loop
**SIH 2026 — Problem Statement ID**: SIH26155 (NTRO)

---

## 1. Overview & Core Differentiator
Phase 7 implements SentinelX's primary architectural tenet: **"Teach Once. Audit Forever."**

In heterogeneous and legacy network environments, operators frequently encounter proprietary, unseen, or customized syntax (such as `Vendor-X` switches with `set xyz-timeout 900`). Instead of requiring hardcoded software rewrites or brittle LLM guesses on every audit:
1. SentinelX captures unmapped commands as an `UnknownPatternCase`.
2. The AI reasoning engine (`NVIDIA Nemotron 3 Ultra`) formulates a candidate semantic hypothesis (`management.session_timeout_seconds`, Confidence: 0.85).
3. The human operator validates or corrects the mapping in a 1-click HITL console.
4. SentinelX compiles the confirmed mapping into a deterministic regular expression rule and saves it into persistent memory with full audit provenance.
5. All subsequent audits of that device—or any other device from that vendor—parse **100% deterministically with 1.0 confidence**, never prompting the operator again.

---

## 2. 'Teach Once. Audit Forever.' Lifecycle Architecture

```
[Unseen Syntax: 'set xyz-timeout 900']
                │
                ▼
      ┌──────────────────┐
      │  GenericParser   │ ──► Flags UnknownPatternCase (Candidate=None, Conf=0.25)
      └─────────┬────────┘
                │
                ▼
      ┌──────────────────┐
      │  TrainingAgent   │ ──► Proposes: 'management.session_timeout_seconds' (Conf=0.85)
      └─────────┬────────┘
                │
                ▼
  ┌───────────────────────────┐
  │ Human-in-the-Loop Console │ ──► SecOps Administrator clicks 'Confirm & Teach SentinelX'
  └─────────────┬─────────────┘
                │
                ▼
  ┌───────────────────────────┐
  │  Deterministic Compiler   │ ──► Generates regex: '^set\s+xyz-timeout\s+(?P<value>\d+)'
  └─────────────┬─────────────┘
                │
                ▼
  ┌───────────────────────────┐
  │ Learned Mappings Memory   │ ──► Saved in persistent DB (Author, Timestamp, Pattern)
  └─────────────┬─────────────┘
                │
                ▼
  ┌───────────────────────────┐
  │    Subsequent Audits      │ ──► Extracts 'management.session_timeout_seconds: 900'
  │   (Zero-Human Effort)     │     with 1.0 Confidence and 0 Unknown Pattern Warnings!
  └───────────────────────────┘
```

---

## 3. Verification & Test Metrics
- **Pytest Suite**: **49 / 49 tests passed** (100% pass rate).
- **Next.js Production Build**: **Compiled successfully** with zero type or lint errors.
- **End-to-End Lifecycle Verified**: `test_teach_once_audit_forever_lifecycle` verified initial capture $\to$ human feedback $\to$ re-audit $\to$ second device automated extraction.
