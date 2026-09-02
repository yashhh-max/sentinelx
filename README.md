# SentinelX: AI-Driven Multi-Vendor Network Security Compliance Auditor

<p align="center">
  <strong>SIH 2026 — Problem Statement ID: SIH26155</strong><br>
  <strong>Organization: National Technical Research Organisation (NTRO)</strong><br>
  <strong>Theme: Cybersecurity / Blockchain</strong><br>
  <strong>Team: Chakravyuha</strong>
</p>

<p align="center">
  <em>"Teach Once. Audit Forever."</em><br>
  <em>"Different Vendors. One Security Language."</em>
</p>

---

## 1. Executive Problem Statement
Enterprise and critical national infrastructure networks run on heterogeneous hardware from vendors like **Cisco (IOS/NX-OS)**, **Juniper (Junos)**, **Palo Alto (PAN-OS)**, and proprietary firmware. 
Auditing these configurations manually or with static scripts creates severe challenges:
1. **Vendor Syntax Fragmentation**: Each vendor expresses identical security policies (e.g., SSH version, inactive session timeouts, syslog forwarding) with completely different command syntaxes.
2. **Configuration Drift & Inaccurate Scans**: Generic regex scanners produce unacceptable false-positive rates by failing to interpret compensating controls or context.
3. **Previously Unseen Syntax**: When new firmware or unknown vendors are encountered, traditional tools fail with `UNKNOWN COMMAND`.

---

## 2. The SentinelX Solution
SentinelX is an adaptive multi-agent security compliance platform featuring an **autonomous agent orchestration runtime**, **vendor-neutral normalized security schemas**, **deterministic rule engines**, **adversarial verification**, and **tamper-evident hash chain evidence recording**.

### Signature Differentiator: "Teach Once. Audit Forever."
When SentinelX encounters an unknown configuration pattern, it does **not** fail with an error. Instead, it activates a human-in-the-loop adaptive mapping flow:
1. **Detection**: `UnknownPatternAgent` flags unseen syntax (e.g. `set xyz-timeout 900`).
2. **Suggestion**: Presents semantic interpretations (`Session Timeout`, `Authentication`, `Logging`).
3. **Admin Verification**: SecOps administrator selects or confirms the semantic mapping (`management.session_timeout = 900s`).
4. **Adaptive Persistence**: The mapping is saved to the knowledge database.
5. **Zero Redeployment**: All subsequent audits across the network automatically recognize the syntax without requiring backend redeployment or code changes.

---

## 3. Multi-Agent Orchestration Architecture

SentinelX executes our own dedicated **Agent Runtime** (`backend/app/agents/`) with a pluggable **LLM Provider Abstraction** (`backend/app/providers/`):

```
                       ┌─────────────────────────────────────────┐
                       │           SENTINELX RUNTIME             │
                       │    (Audit Orchestration & State)        │
                       └────────────────────┬────────────────────┘
                                            │
  ┌──────────────────┬──────────────────────┼─────────────────────┬──────────────────┐
  ▼                  ▼                      ▼                     ▼                  ▼
Ingestion      Vendor Identify           Parser               Normalizer        Compliance
(Hash & Lines) (Cisco/Juniper/X)     (AST / Slices)        (Neutral Schema)   (CIS/NIST Engine)
  │                  │                      │                     │                  │
  └──────────────────┴──────────────────────┼─────────────────────┴──────────────────┘
                                            │
  ┌──────────────────┬──────────────────────┼─────────────────────┬──────────────────┐
  ▼                  ▼                      ▼                     ▼                  ▼
Risk Analyzer   Adversarial Verifier    Remediation           Validation       Human Approval
(CVSS / Impact) (Tries to Prove Wrong)  (Vendor CLI Fixes)    (Syntax Check)   (SecOps Gateway)
                                            │
                                            ▼
                                   Evidence Hash Ledger
                                (Tamper-Evident SHA-256)
                                            │
                                            ▼
                                  Adaptive Memory Agent
                               ("Teach Once. Audit Forever")
```

### Safety & LLM Role Boundary
- **NVIDIA Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b`)**: Used for semantic interpretation, long-context reasoning, unknown pattern candidate extraction, adversarial verification challenges, and remediation planning.
- **Deterministic Rule Engine**: Governs all final PASS/FAIL compliance decisions. **LLMs are never allowed to invent or hallucinate compliance outcomes**.
- **Adversarial Verifier**: Tries to challenge and disprove non-compliant findings before alerting SecOps to prevent false positives.
- **Credential Sanitization**: Passwords, tokens, SNMP community strings, and secret keys are automatically redacted before sending prompts to LLMs.

---

## 4. Quick Start & Execution

### Prerequisites
- Python 3.11+
- Node.js 18+ & npm
- PostgreSQL (or automated local SQLite fallback for instant zero-dependency testing)

### Backend Setup
```bash
# Navigate to backend directory
cd backend

# Install dependencies
pip install -r requirements.txt

# Start backend server
uvicorn app.main:app --reload --port 8000
```
- API Base: `http://localhost:8000/api/v1`
- Interactive Swagger Documentation: `http://localhost:8000/docs`

### Frontend Setup
```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start Next.js development server
npm run dev
```
- Visual Console: `http://localhost:3000`
- React Flow Visual Workflow: `http://localhost:3000/workflow`
- Replay Player: `http://localhost:3000/replay`

### View the Workflow

Start:
```bash
python scripts/start_demo.py
```

Open:
- Dashboard: `http://localhost:3000`
- Workflow: `http://localhost:3000/workflow`
- Replay: `http://localhost:3000/replay`

---

## 5. SentinelX Copilot (AI Cybersecurity Control Plane)

SentinelX Copilot is a natural-language security interface powered by **NVIDIA Nemotron 3 Ultra** (`nvidia/nemotron-3-ultra-550b-a55b`) that allows SecOps teams to ask natural language questions grounded in live audit records, deterministic verification, and cryptographic hash chains.

```
                      USER (Natural Language)
                                │
                                ▼
                       SENTINELX COPILOT
                                │
                                ▼
                   NVIDIA NEMOTRON 3 ULTRA
                                │
                                ▼
                           TOOL ROUTER
              ┌─────────────────┼─────────────────┐
              ▼                 ▼                 ▼
          READ TOOLS        SAFE TOOLS       ACTION TOOLS
         (18 Tools)        (Simulation)       (Approval)
              │                 │                 │
              └─────────────────┼─────────────────┘
                                ▼
                     EVIDENCE-BACKED ANSWER
                  (Citations + Actions + Proof)
```

### Key Capabilities:
- **Evidence-Grounded Inquiries**: "Why was Router-17 marked non-compliant?" -> Returns exact source lines (`router17_perimeter.cfg:L143-L146`), CIS policy comparison, and verifier counter-hypothesis analysis.
- **Cryptographic Ledger Proof**: "Verify the audit integrity of AUD-DEMO-001" -> Recalculates SHA-256 block hash chain from genesis to tip to prove zero tampering.
- **Governed Remediation & Human Approval**: Proposes reversible CLI runbooks (`ip ssh version 2`) with zero-traffic-drop validation, strictly gating execution behind SecOps human approval.
- **Prompt Injection Defense**: Untrusted configuration files are isolated and sanitized to prevent prompt override or secret exfiltration.

---

## 6. Environment Variables (`.env`)

| Variable | Description | Default |
| :--- | :--- | :--- |
| `LLM_PROVIDER` | Active LLM Provider (`nvidia`, `local`, `openai`, `lyzr`) | `nvidia` |
| `NVIDIA_API_KEY` | NVIDIA API Key for Nemotron 3 Ultra | `""` |
| `NVIDIA_BASE_URL` | NVIDIA API Endpoint Base URL | `https://integrate.api.nvidia.com/v1` |
| `NVIDIA_MODEL` | Official NVIDIA Reasoning Model | `nvidia/nemotron-3-ultra-550b-a55b` |
| `DEMO_MODE` | Enable offline deterministic execution mode | `true` |
| `DATABASE_URL` | Database Connection URL | `sqlite+aiosqlite:///./sentinelx.db` |

---

## 7. Running Tests

```bash
# Run backend test suite (83 automated test cases)
pytest backend/tests -v
```

---

## 8. SIH 2026 Phase Roadmap
- [x] **Phase 1**: Repository structure, Agent interface, Provider abstraction, Database models, Workflow schema, React Flow workflow skeleton, Synthetic datasets, Tests.
- [x] **Phase 2**: Configuration ingestion, AST Parser, Line-level evidence slicing, Deterministic vendor identification.
- [x] **Phase 3**: Vendor-neutral normalization engine, Deterministic CIS & NIST rule evaluation.
- [x] **Phase 4**: NVIDIA Nemotron structured output layer, End-to-end audit orchestrator.
- [x] **Phase 5**: Contextual risk calculation, Adversarial verifier agent.
- [x] **Phase 6**: Vendor remediation generation, CLI validation engine, Human approval gateway.
- [x] **Phase 7**: Adaptive knowledge memory & "Teach Once. Audit Forever" UI loop.
- [x] **Phase 8**: Tamper-evident cryptographic hash-chain evidence ledger, CISO Executive & Technical Reporting, CSV/JSON Exports.
- [x] **Phase 9**: Interactive 5-tab Next.js 14 SOC Console (Graph, Findings, Remediation, Teach Once, Executive Report).
- [x] **Phase 10**: Full automated test suite (83/83 pytest passing, 0 build errors).
- [x] **Post-Freeze Enhancement**: SentinelX Copilot — Natural-Language Security Control Plane powered by NVIDIA Nemotron with RBAC and 22 grounded tools.


