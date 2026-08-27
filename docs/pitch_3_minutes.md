# SentinelX — 3-Minute SIH 2026 Pitch & Live Walkthrough
**Problem Statement**: SIH26155 (NTRO — National Technical Research Organisation)  
**Team**: Chakravyuha

---

## Pitch Timeline & Delivery

### [0:00 - 0:30] The Problem & The Gap
"Honorable jury, national security infrastructure operates on a deeply heterogeneous mix of network devices — Cisco IOS routers, Juniper Junos firewalls, and proprietary switches. Today, compliance auditing is manual, taking weeks per device. Human auditors suffer syntax fatigue, missing critical vulnerabilities like unencrypted Telnet or infinite timeouts, while producing zero cryptographic proof of audit authenticity."

### [0:30 - 1:00] The SentinelX Solution
"We built **SentinelX**: the first AI-driven compliance auditor that converts heterogeneous vendor syntax into a single normalized security language. It does not replace deterministic engineering with fuzzy AI — rather, it bounds **NVIDIA Nemotron** within a layered Abstract Syntax Tree (AST) architecture to deliver verifiable, sub-millisecond audits."

### [1:00 - 1:50] Multi-Agent Workflow & Verification
"In our live system, raw configurations pass through our **Ingestion Agent** where credentials and private keys are redacted. The **Vendor Identification Agent** classifies dialects with **100% accuracy**. Our **Layered AST Parser** extracts line-indexed evidence into a unified dotted-path schema with **97.1% coverage**.
When the **Compliance Agent** evaluates CIS benchmarks, our **Adversarial Verifier** powered by NVIDIA Nemotron actively challenges candidate violations against compensating ACLs, reducing false positives by 100% on protected management interfaces. For confirmed violations, our **Remediation Agent** generates reverse playbooks and validates them with AST dry-runs before requiring Human-in-the-Loop approval."

### [1:50 - 2:30] 'Teach Once. Audit Forever.' Hero Flow
"The true breakthrough is our adaptive learning loop. When an unknown proprietary command appears — like `set xyz-timeout 900` on Vendor-X — SentinelX flags it as an Unknown Pattern. An administrator teaches SentinelX once by selecting 'Session Timeout'. SentinelX compiles this into deterministic regex memory. On all future audits, SentinelX parses it with 1.0 confidence and zero human intervention."

### [2:30 - 3:00] Cryptographic Proof, Benchmark & Conclusion
"Every action from ingestion to approval is sealed in an **8-block SHA-256 tamper-evident ledger**, verifiable in real-time. Empirically tested across 32 heterogeneous configurations, SentinelX achieves **85.2% balanced F1 accuracy**, **97.1% evidence coverage**, and sub-millisecond AST execution.
SentinelX: *Different Vendors. One Security Language. Teach Once. Audit Forever.*"
