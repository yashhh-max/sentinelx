# SentinelX — SIH 2026 Live Jury Demonstration Script
**Target Duration**: Exactly 3 Minutes (180 Seconds)  
**Problem Statement**: SIH26155 (NTRO)  
**Team**: Chakravyuha

---

## 1. Demonstration Timeline & Action Checklist

| Timestamp | UI Screen & Action | Presenter Narration | Visual Highlight |
| :--- | :--- | :--- | :--- |
| **0:00 - 0:20** | **Home / SOC Console** (`/soc`)<br/>Click *"Run Jury Demo"* button. | "Welcome judges. This is SentinelX. We are auditing a multi-vendor network with Cisco IOS, Juniper Junos, and an unknown proprietary switch." | Posture score initial state, 12 monitored nodes. |
| **0:20 - 0:35** | **Workflow Canvas** (`/workflow`)<br/>Upload multi-vendor bundle. | "Our Ingestion Agent redacts passwords and passes sanitised configs to the Vendor Identification Agent, which classifies dialects with 100% accuracy." | Live SSE nodes pulsing from Ingestion → Vendor ID → Parser. |
| **0:35 - 0:55** | **Parser & Normalizer Nodes** | "Our layered AST parser extracts line-indexed evidence into a unified dotted-path schema, achieving 97.1% evidence coverage." | Visual AST token extraction with line numbers. |
| **0:55 - 1:15** | **Compliance & Risk Nodes** | "The Compliance Agent applies CIS benchmarks. It detects plaintext Telnet on Cisco line vty and insecure SSH on legacy border nodes." | Critical & High severity badges with CVSS v3.1 scores. |
| **1:15 - 1:35** | **Adversarial Verifier Node** | "Unlike naive scanners, our Adversarial Verifier powered by NVIDIA Nemotron tests if access-lists protect the line, successfully eliminating false alarms." | Verifier verdict badge: `CONFIRMED` or `LIKELY_FALSE`. |
| **1:35 - 1:55** | **Remediation & Dry-Run** | "Remediation Agent generates rollback playbooks and runs an AST dry-run to guarantee the fix passes compliance before execution." | Generated CLI diff with `Validation: PASS` indicator. |
| **1:55 - 2:15** | **HITL Approval & Report** | "An operator approves the change. A comprehensive PDF and tamper-evident audit report is compiled instantly." | Click *"Approve Remediation"*; download executive PDF. |
| **2:15 - 2:45** | **'Teach Once' Hero Flow** (`/replay` or `/workflow`) | "Here is Vendor-X command `set xyz-timeout 900`. The system flags it as unknown. The admin maps it to Session Timeout once. On second audit, it is 100% recognized automatically." | Operator selects dropdown → saves → second audit parses instantly. |
| **2:45 - 2:55** | **Audit Trail Ledger** (`/replay`)<br/>Click *"Verify Hash Chain"*. | "Every step is chained in an immutable SHA-256 ledger. Click verify: 8 of 8 blocks cryptographically intact." | Green banner: `✓ ALL BLOCKS VERIFIED (100% Intact)`. |
| **2:55 - 3:00** | **Closing Tagline** | "Different Vendors. One Security Language. Teach Once. Audit Forever. Thank you." | Logo & SIH summary slide. |
