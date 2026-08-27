# SentinelX — 60-Second SIH 2026 Executive Pitch
**Problem Statement**: SIH26155 (NTRO — National Technical Research Organisation)  
**Team**: Chakravyuha

---

> "Good morning, jury. In organizations like NTRO, security teams manage thousands of multi-vendor firewalls and routers. A critical control as simple as enforcing SSHv2 or disabling Telnet requires vastly different CLI syntax on Cisco IOS, Juniper Junos, and proprietary switches.
> 
> Traditional regex tools fail because they lack hierarchical context, generating over 70% false alarms and missing compensating loopback filters.
> 
> **SentinelX** solves this through a three-layer agentic architecture:
> 1. **Deterministic AST Parsing & Normalization**: Extracts 1-indexed line evidence and maps configurations to a unified dotted-path taxonomy with **97.1% coverage**.
> 2. **Adversarial Verification with NVIDIA Nemotron**: Audits CIS and NIST benchmarks, actively testing candidate findings against compensating access-lists to eliminate false alarms.
> 3. **'Teach Once. Audit Forever.' Adaptive Memory**: When an unknown proprietary command appears, an administrator maps it once. SentinelX compiles this into deterministic regex memory, achieving **100% recognition on all future audits**.
> 
> Every finding is validated via AST dry-runs and sealed in an **8-block SHA-256 tamper-evident ledger** in under **48 milliseconds**.
> 
> *SentinelX: Teach Once. Audit Forever.*"
