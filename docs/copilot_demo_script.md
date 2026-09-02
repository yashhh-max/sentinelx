# SentinelX Copilot Jury Demo Script

### SIH 2026 Jury Presentation & Demonstration Walkthrough

This script provides the step-by-step canonical demo sequence to showcase SentinelX Copilot's evidence grounding, adversarial verification reasoning, and human governance.

---

## 🎬 3-Minute Live Jury Sequence

### Step 1: Open SentinelX Dashboard & Launch Copilot
1. Navigate to `http://localhost:3000`.
2. Click the floating **`[ SENTINELX COPILOT ]`** launcher button (or header `[ Copilot ]` toggle).
3. Point out the live telemetry badge: **`● NEMOTRON ONLINE`** (or **`● LOCAL GROUNDING ENGINE`**).

### Step 2: Global Security Posture Query
**Prompt:**
> *"Which devices have the highest risk in the network?"*

**Expected Copilot Response:**
- Copilot calls `get_risk_assessment()` and `get_devices()`.
- Identifies **Router-17-Core** (Score: `9.8/10`, Criticality: `CRITICAL`).
- Highlights 1 Critical finding (SSH v1), 2 High findings (Telnet, AAA disabled).

---

### Step 3: Finding Non-Compliance & Evidence Grounding (The Core Wow Moment)
**Prompt:**
> *"Why was Router-17 marked non-compliant for SSH?"*

**Expected Copilot Response:**
- Copilot executes `get_finding(finding_id="FND-0017")`.
- Explains the violation: normalized configuration has `SSH v1` enabled, while CIS Benchmark v4.0.0 strictly requires `SSH v2`.
- Displays **Inline Evidence Card**: `router17_perimeter.cfg:L143-L146` (`ip ssh version 1`).
- Highlights **Adversarial Verifier Analysis**: Confirmed that port 22 is exposed with no compensating ACLs.

---

### Step 4: Remediation Playbook & Zero-Traffic-Drop Guarantee
**Prompt:**
> *"Can you fix Router-17?"*

**Expected Copilot Response:**
- Copilot executes `get_remediation_plan()` and `validate_remediation()`.
- Responds:
  > *"I have prepared a verified Cisco IOS remediation runbook and validated zero traffic drop in the management plane. However, high-risk changes require explicit human SecOps authorization."*
- Displays proposed CLI commands (`ip ssh version 2`, `ip ssh time-out 60`).
- Displays 100% reversible rollback command (`ip ssh version 1`).
- Renders **`[ REQUEST HUMAN APPROVAL ]`** action button.

---

### Step 5: Cryptographic Audit Ledger Verification
**Prompt:**
> *"Verify the audit integrity of AUD-DEMO-001. Is this ledger trustworthy?"*

**Expected Copilot Response:**
- Copilot executes `verify_audit_chain(audit_id="AUD-DEMO-001")`.
- Recalculates SHA-256 block hashes from genesis to tip.
- Returns **`Audit Integrity: VERIFIED (8 / 8 Blocks Valid)`** with tip hash.

---

### Step 6: Adaptive Learning Query ("Teach Once. Audit Forever.")
**Prompt:**
> *"What proprietary syntax did SentinelX learn recently?"*

**Expected Copilot Response:**
- Copilot executes `get_learned_mappings()`.
- Explains the learned mapping for `Vendor-X`: `set xyz-timeout {val}` $\rightarrow$ `management.session_timeout_seconds`.
