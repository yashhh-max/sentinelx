# SentinelX — Official SIH 2026 Final Jury Runbook
**Problem Statement**: SIH26155 (NTRO — National Technical Research Organisation)  
**Team**: Chakravyuha  
**Release**: `v1.0.0-sih2026`

---

## 1. Step-by-Step Jury Demonstration Protocol (180 Seconds)

```
[0:00] PROBLEM
       • Open SOC Dashboard at http://localhost:3000/soc
       • Highlight the 3 vendor silos: Cisco IOS, Juniper Junos, and Vendor-X.

[0:20] UPLOAD CONFIGURATIONS
       • Navigate to http://localhost:3000/workflow
       • Click "Run Jury Demo" or ingest `synthetic_multi_vendor.cfg`.

[0:35] WORKFLOW STARTS
       • Observe real-time EventBus SSE execution:
         Orchestrator → Ingestion (Sanitization) → Vendor ID → Parser.

[0:50] VENDOR DETECTION
       • Point out 100% vendor identification accuracy (Cisco IOS-XE, Juniper Junos, Vendor-X).

[1:00] NORMALIZATION
       • Show Dotted-Path Normalization with 97.1% coverage and line-level citations.

[1:10] COMPLIANCE FINDINGS
       • Show active CIS violations: Telnet enabled on Cisco, unencrypted service on Juniper.

[1:20] RISK ANALYSIS
       • Inspect CVSS v3.1 scoring: 9.8 Critical for Telnet exposure.

[1:30] ADVERSARIAL VERIFICATION
       • Show the Adversarial Verifier checking loopback ACLs and loopback filters.

[1:40] REMEDIATION
       • View generated rollback script (`transport input ssh`).

[1:50] VALIDATION
       • Point out `Validation: PASS` (AST dry-run proves the fix works before deployment).

[2:00] HUMAN APPROVAL
       • Click "Approve Remediation" (Strict HITL security gate).

[2:10] REPORT
       • Download or view the multi-tier PDF executive & technical report.

[2:20] UNKNOWN VENDOR PATTERN
       • Ingest Vendor-X configuration with `set xyz-timeout 900`.
       • System flags "UNKNOWN PATTERN (Confidence: 0.25)".

[2:30] TEACH SENTINELX
       • Administrator selects "Session Timeout" from the candidate dropdown.
       • Click "Confirm & Save Mapping".

[2:40] SECOND AUDIT
       • Re-audit Vendor-X configuration.

[2:50] RECOGNIZED
       • Command parsed automatically with Confidence: 1.0; compliance evaluated.

[2:55] VERIFY AUDIT CHAIN
       • Click "Verify Hash Chain".
       • Show green badge: "✓ ALL 8 BLOCKS VERIFIED (100% Intact)".

[3:00] FINAL MESSAGE
       • "Different Vendors. One Security Language. Teach Once. Audit Forever."
```
