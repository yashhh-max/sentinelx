# SentinelX — SIH 2026 Jury Pitch Playbook
**Problem Statement ID**: SIH26155 (NTRO — National Technical Research Organisation)  
**Team**: Chakravyuha  
**Primary Tagline**: *"Teach Once. Audit Forever."*  
**Secondary Tagline**: *"Different Vendors. One Security Language."*

---

## 1. The 30-Second Elevator Pitch (The Hook)
> "Honorable judges, critical national infrastructure runs on heterogeneous network hardware — Cisco, Juniper, and proprietary routers. Today, auditing compliance across these vendors takes weeks of manual syntax inspection, leading to human fatigue, missed vulnerabilities, and zero cryptographic proof.
> 
> We built **SentinelX**: the first AI-driven multi-vendor compliance auditor that maps heterogeneous CLI syntax into a single security language. Powered by **NVIDIA Nemotron** and deterministic AST parsing, SentinelX audits configurations in **48 milliseconds**, challenges false positives with an Adversarial Verifier, secures audit trails with an immutable **SHA-256 hash-chain ledger**, and features **'Teach Once. Audit Forever.'** adaptive learning. SentinelX transforms months of manual audit toil into instantaneous, tamper-evident security governance."

---

## 2. The 60-Second Pitch (The Value Proposition)
> "Good morning, jury. In organizations like NTRO, security teams manage thousands of multi-vendor firewalls and routers. A command as simple as disabling Telnet or enabling AAA has a completely different syntax on Cisco IOS, Juniper Junos, and proprietary switches.
> 
> Traditional regex tools fail because they lack context, generating over 70% false alarms or missing compensating access lists.
> 
> **SentinelX** solves this through a three-layer agentic architecture:
> 1. **Deterministic AST Parsing & Normalization**: Extracts line-level evidence and maps configurations to a unified dotted-path taxonomy with **97.1% coverage**.
> 2. **Adversarial Verification via NVIDIA Nemotron**: Evaluates CIS and NIST SP 800-53 controls and tests candidate violations against compensating ACLs to eliminate false positives.
> 3. **Adaptive Human-in-the-Loop Memory**: When an unknown proprietary command appears, an operator maps it once. SentinelX compiles this into deterministic regex memory, achieving **100% recognition on all future audits**.
> 
> With **85.2% precision and recall**, **100% vendor detection**, and cryptographic hash-chain verification, SentinelX delivers enterprise audit readiness at sub-millisecond speeds."

---

## 3. The 3-Minute Live Demo Pitch (Executive & Jury Walkthrough)
> "Respected evaluators, let us demonstrate SentinelX live on a heterogeneous network consisting of Cisco IOS-XE, Juniper Junos, and an unknown proprietary switch.
> 
> *(Clicking 'Run Jury Demo')*
> 
> **[0:00 - 0:45] Ingestion & Parsing**: As raw configuration files are ingested, our Ingestion Agent automatically redacts sensitive credentials. The Vendor Identification Agent classifies the dialects with **100% accuracy**. Notice our Layered AST Parser tracking context blocks — extracting line numbers for every security attribute.
> 
> **[0:45 - 1:30] Normalization & Compliance**: All configurations are converted into our unified schema. The Compliance Agent evaluates CIS benchmarks. On Cisco, it flags plaintext Telnet active on line vty. On Juniper, it catches an unencrypted service.
> 
> **[1:30 - 2:00] Adversarial Verification & Remediation**: In a naive system, an ACL-protected VTY line would trigger a false alarm. SentinelX’s Adversarial Verifier tests this hypothesis, detects the compensating `access-class 10 in`, and suppresses the false positive. For confirmed violations, our Remediation Agent synthesizes vendor-specific reverse playbooks and runs an AST dry-run to prove the fix before human approval.
> 
> **[2:00 - 2:35] 'Teach Once. Audit Forever.' Hero Flow**: Here is a proprietary switch using the unknown command `set xyz-timeout 900`. SentinelX flags this as an Unknown Pattern. The administrator confirms it represents Session Timeout. SentinelX saves this to training memory. When we re-run the audit, SentinelX parses it with 1.0 confidence and zero operator intervention.
> 
> **[2:35 - 3:00] Cryptographic Proof & Summary**: Every action from ingestion to approval is sealed into an 8-block SHA-256 hash chain. One click on 'Verify Integrity' proves mathematically that no evidence was altered.
> 
> SentinelX: *Different Vendors. One Security Language. Teach Once. Audit Forever.*"

---

## 4. The 5-Minute Deep Technical Explanation
*(For technical and cybersecurity deep-dive sessions with judges)*
- **Architecture**: Decoupled deterministic preprocessing (FastAPI / AST lexer) + Deep reasoning layer (NVIDIA Nemotron 3 Reasoning Family) + Cryptographic governance (SHA-256 block ledger).
- **Zero Hallucination Constraint**: LLMs are never permitted to write PASS/FAIL booleans or inject unvalidated CLI commands. The deterministic rule engine bounds all evaluation.
- **Empirical Accuracy**: Evaluated on 32 version-controlled scenarios across Cisco, Juniper, and Vendor-X, achieving 85.2% balanced F1 score, 97.1% evidence coverage, and 100% hash chain verification.
