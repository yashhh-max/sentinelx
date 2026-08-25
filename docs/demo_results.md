# SentinelX Canonical Demonstration & Measured Evaluation Results
**SIH 2026 — Problem Statement ID**: SIH26155 (NTRO)

---

## 1. Official Demonstration Run: `AUD-DEMO-001`
- **Target Device**: `edge-gw-01.cfg` (Cisco IOS-XE Gateway)
- **Evaluation Baseline**: CIS Benchmark Level 1 & NIST SP 800-53
- **Initial Posture**: **NON-COMPLIANT (Score: 20.0%)**
  - Finding 1: Telnet allowed on VTY management lines (`CIS-TELNET-002`)
  - Finding 2: Legacy SSH protocol v1 enabled (`CIS-SSH-001`)
  - Finding 3: Central syslog logging disabled (`CIS-LOG-003`)
  - Finding 4: AAA authentication disabled (`CIS-AUTH-004`)
- **Adversarial Verification**: Verified finding severity; verified zero compensating access-lists.
- **Remediation**: Generated Cisco IOS CLI correction playbook:
  ```text
  line vty 0 4
   transport input ssh
  ip ssh version 2
  logging host 198.51.100.50
  aaa new-model
  ```
- **Post-Remediation Validated Score**: **100.0% COMPLIANT**
- **Evidence Ledger**: Sealed into 8-block SHA-256 cryptographic hash chain.

---

## 2. SIH Value Proposition Summary
1. **Heterogeneous Agility**: Audits Cisco, Juniper, and unmapped proprietary switches with a single unified engine.
2. **Teach Once. Audit Forever**: Single-shot human confirmation permanently trains the AST memory across entire network device fleets.
3. **Adversarial Verifier**: Prevents false positive alerts on protected interfaces.
4. **Non-Repudiation**: Blockchain-ready cryptographic hash chains prevent post-audit evidence tampering.
