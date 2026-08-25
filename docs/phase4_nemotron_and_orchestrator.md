# SentinelX — Phase 4: NVIDIA Nemotron Integration & Master Orchestrator
**SIH 2026 — Problem Statement ID**: SIH26155 (NTRO)

---

## 1. Overview & Core Architecture
Phase 4 introduces the master orchestration and autonomous planning engine for SentinelX, driven by NVIDIA Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b`) with deterministic execution guarantees.

### Key Architectural Boundaries:
- **`OrchestratorAgent`**: Creates dynamic, context-aware `AuditPlan` models tailored to device criticality, delegates tasks across autonomous agents, tracks duration and state transitions, and aggregates tamper-evident line evidence.
- **NVIDIA Nemotron 3 Ultra**: Primary reasoning engine behind the `BaseLLMProvider` abstraction. Operates via OpenAI-compatible endpoint `https://integrate.api.nvidia.com/v1` with Pydantic JSON schema extraction, self-healing retries, and pre-call credential sanitization.
- **Local Fallback Engine (`LocalProvider`)**: Enables 100% offline, zero-network execution when `DEMO_MODE=true` or when no paid API key is present.

---

## 2. Dynamic Audit Execution Plan

When an audit request is received, `OrchestratorAgent` dynamically constructs an `AuditPlan` composed of ordered steps:

```
[Audit Request]
       │
       ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                     OrchestratorAgent                       │
 │  * Synthesizes 5-step dynamic AuditPlan                     │
 │  * Emits STAGE_STARTED event to EventBus                    │
 └─────────────────────────────┬───────────────────────────────┘
                               │
         ┌─────────────────────┼─────────────────────┐
         ▼                     ▼                     ▼
     [Step 1]              [Step 2]              [Step 3]
  IngestionAgent     VendorIdentAgent          AST Parser
  (Hash & Redact)    (Cisco/Juniper/X)     (Extract Evidence)
         │                     │                     │
         └─────────────────────┼─────────────────────┘
                               │
         ┌─────────────────────┴─────────────────────┐
         ▼                                           ▼
     [Step 4]                                    [Step 5]
 NormalizationAgent                           ComplianceAgent
 (Vendor-Neutral Schema)                 (Deterministic Rules)
                               │
                               ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                    OrchestratorOutput                       │
 │  * Audit Plan Execution Summary                             │
 │  * Compliance Score % & Severity Breakdown                  │
 │  * Aggregated Line-Level Evidence References                │
 └─────────────────────────────────────────────────────────────┘
```

---

## 3. API Endpoints

1. `POST /api/v1/orchestrator/audit`:
   - Inputs: `filename`, `content`, `framework`, `device_criticality`.
   - Returns: Complete `OrchestratorOutput` with execution timeline, score, findings, and evidence references.
2. `GET /api/v1/orchestrator/audit/{audit_id}/plan`:
   - Retrieves the structured `AuditPlan` and step completion states for an audit.

---

## 4. Verification Metrics
- **Pytest Suite**: **40 / 40 tests passed** (100% pass rate).
- **Next.js Production Build**: **Passed** with zero type or lint errors.
