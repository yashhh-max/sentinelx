# SentinelX — Phase 6: Remediation Runbooks & Impact Prediction Engine
**SIH 2026 — Problem Statement ID**: SIH26155 (NTRO)

---

## 1. Overview & Change Safety Guarantee
Phase 6 establishes the automated remediation and reversibility layer for SentinelX:
- **`RemediationAgent`**: Synthesizes vendor-specific configuration CLI scripts tailored to the exact device operating system (e.g. Cisco IOS, Juniper Junos).
- **Exact Rollback Commands**: Every remediation command is paired with an exact inverse undo command (`combined_rollback_script`).
- **Impact Prediction Engine**: Evaluates operational risks before deploying changes to live infrastructure, identifying potential session terminations, traffic interruptions, or reload requirements.
- **Human-in-the-Loop Approval Gate**: High-impact or destructive actions (such as altering remote management protocols) require explicit administrator approval (`requires_human_approval=True`).

---

## 2. Remediation Playbook Architecture

```
[Audited Non-Compliant Findings]
                 │
                 ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                      RemediationAgent                       │
 │  * Synthesizes vendor-specific CLI correction commands      │
 │  * Pairs each fix with an exact Rollback Script             │
 │  * Evaluates prerequisites & safety precautions             │
 └──────────────────────────────┬──────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                   Impact Prediction Engine                  │
 │  * Disconnects Active Admin Sessions? (e.g. Telnet -> SSH)  │
 │  * Traffic Drop Risk? (Guaranteed Zero for Mgmt Controls)   │
 │  * Requires Reboot? (NO)                                    │
 │  * Blast Radius: LOCAL_MANAGEMENT                           │
 └──────────────────────────────┬──────────────────────────────┘
                                │
                                ▼
 ┌─────────────────────────────────────────────────────────────┐
 │                 Human Approval Safety Gate                  │
 │  * SecOps confirmation required for high-risk actions       │
 │  * Interactive toggle in SentinelX Console                  │
 └─────────────────────────────────────────────────────────────┘
```

---

## 3. Verified Sample Remediation & Rollback Runbook (Cisco IOS)

### Control: `CIS-TELNET-002` (Telnet Protocol Enabled)
- **Remediation CLI**:
  ```cisco
  configure terminal
  line vty 0 4
   transport input ssh
   exit
  write memory
  ```
- **Reversible Rollback**:
  ```cisco
  configure terminal
  line vty 0 4
   transport input telnet ssh
   exit
  write memory
  ```
- **Impact Prediction**: `disconnects_active_sessions=True` (Telnet admins disconnected), `causes_traffic_drop=False`.
- **Prerequisite**: *"Verify active SSH connectivity and administrator keys prior to disabling Telnet."*

---

## 4. Verification & Test Metrics
- **Pytest Suite**: **46 / 46 tests passed** (100% pass rate).
- **Next.js Production Build**: **Compiled successfully** with zero type or lint errors.
