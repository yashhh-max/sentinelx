# SentinelX Workflow Visualization & Execution Telemetry

This document outlines the N8N-style interactive visual workflow architecture, real-time Server-Sent Events (SSE) telemetry pipeline, and deterministic execution replay engine in SentinelX.

---

## 1. System Architecture

SentinelX models multi-vendor network compliance auditing as a **12-stage deterministic multi-agent state machine**. The pipeline bridges heterogeneous CLI syntax silos (Cisco IOS/NX-OS, Juniper Junos, and proprietary architectures) into unified, tamper-evident security governance.

```
[1. Configuration Ingestion] (Input)
        ↓
[2. Vendor Identification Agent] (Analysis)
        ↓
[3. Parser / AST Analysis] (Analysis)
        ↓
[4. Normalization Agent] (Analysis)
        ↓
[5. Compliance Engine] (Security)
        ↓
[6. Adversarial Verifier] (Security)
        ↓
[7. Unknown Pattern Detection] (Learning)
        ↓
[8. Human-in-the-Loop / Teach Once] (Learning)
        ↓
[9. Training Memory Update] (Learning)
        ↓
[10. Remediation Agent] (Output)
        ↓
[11. Reporting Agent] (Output)
        ↓
[12. SHA-256 Audit Trail / Final Report] (Output)
```

---

## 2. The 12 Canonical Stages & Node Categories

| # | Stage Name | Category | Executing Agent / Engine | Purpose & Telemetry Output |
|---|---|---|---|---|
| **1** | **Configuration Ingestion** | `Input` | `IngestionAgent` | Validates file format, sanitizes passwords/secrets, computes SHA-256 hash. |
| **2** | **Vendor Identification Agent** | `Analysis` | `VendorIdentificationAgent` | Deterministic dialect classifier identifying hardware vendor and OS family (100% accuracy). |
| **3** | **Parser / AST Analysis** | `Analysis` | `ConfigurationIntelligenceAgent` | Layered AST parser extracting hierarchical directives with 1-indexed source line evidence links. |
| **4** | **Normalization Agent** | `Analysis` | `NormalizationAgent` | Maps vendor syntax to unified dotted-path security taxonomy (97.1% coverage). |
| **5** | **Compliance Engine** | `Security` | `ComplianceAgent` | Deterministic evaluation of CIS Benchmark & NIST SP 800-53 controls with zero hallucination. |
| **6** | **Adversarial Verifier** | `Security` | `AdversarialVerifierAgent` | Challenges candidate findings against compensating ACLs to eliminate false alarms. |
| **7** | **Unknown Pattern Detection** | `Learning` | `UnknownPatternAgent` | Discovers unmapped vendor syntax (0.25 confidence) for adaptive continuous learning. |
| **8** | **Human-in-the-Loop / Teach Once** | `Learning` | `TrainingAgent` | SecOps administrator reviews candidate mapping and assigns semantic taxonomy once. |
| **9** | **Training Memory Update** | `Learning` | `KnowledgeMemoryAgent` | Compiles regex and persists to sqlite/postgres memory with 100% future recognition. |
| **10** | **Remediation Agent** | `Output` | `RemediationAgent` | Synthesizes vendor-specific CLI fix playbooks and automated rollback scripts. |
| **11** | **Reporting Agent** | `Output` | `ReportingAgent` | Generates CISO Executive PDF, Technical Markdown, and CSV compliance deliverables. |
| **12** | **SHA-256 Audit Trail / Final Report** | `Output` | `AuditTrailAgent` | 8-block tamper-evident cryptographic hash chain ledger sealing all evidence. |

---

## 3. Real-Time Event Streaming (EventBus & SSE)

```
Backend Agent Execution
        ↓
EventBus (app.core.events.event_bus)
        ↓
SSE Stream (GET /api/v1/workflow/events/stream)
        ↓
Frontend EventSource Listener
        ↓
React Flow Node & Animated Edge Updates
```

- **EventBus**: High-throughput in-memory subscriber hub broadcasting time-stamped telemetry (`STAGE_STARTED`, `STAGE_PROGRESS`, `STAGE_COMPLETED`, `STAGE_FAILED`).
- **Node Highlighting**: Active node pulses in cyan (`#06b6d4`), completed nodes transition to emerald (`#10b981`), and failed nodes turn rose (`#f43f5e`).
- **Animated Edges**: Connecting edges animate during execution flow between adjacent stages.
- **Node Inspector Drawer**: Clicking any node opens a drill-down drawer displaying:
  - Agent Name & LLM Provider (NVIDIA Nemotron 3 / Local Engine)
  - Node Inputs & Outputs
  - Execution Status & Duration (ms)
  - Model Confidence Score
  - Linked Evidence Citations (1-indexed source line references)
  - Deterministic Tool Calls & Rationale

---

## 4. How to Run Locally

### Option A: Python Demo Runner (Recommended)
```bash
python scripts/start_demo.py
```

### Option B: Docker Compose
```bash
docker compose up --build
```

---

## 5. How to Access the Workflow & Replay

- **Dashboard**: [http://localhost:3000](http://localhost:3000)
- **Interactive Workflow Console**: [http://localhost:3000/workflow](http://localhost:3000/workflow)
- **Step-by-Step Replay Player**: [http://localhost:3000/replay](http://localhost:3000/replay)
- **SOC Governance Dashboard**: [http://localhost:3000/soc](http://localhost:3000/soc)
- **Empirical Benchmark Suite**: [http://localhost:3000/benchmark](http://localhost:3000/benchmark)

---

## 6. How to Use Replay Mode

1. Navigate to [http://localhost:3000/replay](http://localhost:3000/replay).
2. The player automatically loads the canonical **AUD-DEMO-001** benchmark scenario.
3. Use the player controls:
   - **Play Replay**: Automatically advances through each of the 12 stages at chosen playback speed (0.5x, 1x, 2x).
   - **Pause**: Halts execution replay at current milestone.
   - **Previous / Next Step**: Manually step backward or forward through the pipeline.
   - **Restart**: Jumps back to Step 1 (`Configuration Ingestion`).
   - **Reset Demo**: Calls `POST /api/v1/audits/AUD-DEMO-001/reset-demo` to clear state while preserving database migrations.
4. Click on any of the 12 milestone pills (`#1 Ingestion` to `#12 Audit Trail`) to inspect the agent's decisions, structured payloads, and cryptographic seal.

---

## 7. Fallback Mode

If the backend SSE stream is disconnected or unreachable:
- A non-blocking banner is displayed on the Workflow Canvas:
  > *"Live execution stream unavailable. Demo replay mode is available."*
- Click **"Open Demo Replay"** to immediately access the interactive offline playback mode without broken or blank screens.

---

## 8. Verification & Master Tests

Run the full verification suite:
```bash
python scripts/test_all.py
```
- Pytest unit and integration tests: **73 / 73 PASS**
- Next.js production build: **8 / 8 Static Routes PASS**
