# SentinelX — SIH 2026 Comprehensive Jury Q&A Playbook (40+ Questions)
**Problem Statement**: SIH26155 (NTRO — National Technical Research Organisation)  
**Team**: Chakravyuha

---

## Category 1: Architecture & Agentic Design

### Q1: Why do you need multiple agents instead of one large LLM?
**Answer**: A monolithic LLM suffers from context window pollution, high latency, hallucination of syntax rules, and an uninspectable decision path. SentinelX uses a modular multi-agent pipeline where each agent has strict responsibilities: deterministic AST parsing, deterministic normalization, scoped compliance evaluation, and an Adversarial Verifier. This guarantees that deterministic logic is fast and reproducible, while LLM reasoning is focused solely on hypothesis testing and remediation synthesis.

### Q2: Why not just use a traditional regex-based rule engine?
**Answer**: Traditional regex engines fail on heterogeneous networks because:
1. They cannot handle context (e.g., distinguishing whether `login` belongs to `line vty` or `line con`).
2. They cannot reason about compensating controls (e.g., a Telnet daemon protected by an inbound loopback ACL filter).
3. They fail completely on unknown/proprietary syntax.
SentinelX combines deterministic AST parsing with semantic reasoning and adaptive learning memory.

### Q3: What happens when an agent fails or disconnects?
**Answer**: SentinelX includes built-in agent isolation and circuit-breaking. If an external reasoning agent (such as NVIDIA Nemotron) times out or loses internet connectivity, the system automatically falls back to the deterministic `LocalProvider` without crashing the audit pipeline.

---

## Category 2: LLM Integration & Hallucination Prevention

### Q4: How do you prevent LLMs from hallucinating compliance outcomes?
**Answer**: LLMs are never permitted to write boolean `PASS`/`FAIL` compliance outcomes. All compliance evaluations are executed by our deterministic AST `ComplianceEngine` against version-controlled JSON policy rules. The LLM (NVIDIA Nemotron) is used exclusively for:
1. Adversarial hypothesis testing (evaluating if an ACL compensates for a vulnerability).
2. Synthesizing reverse remediation CLI commands.
3. Natural-language executive summaries.
All generated remediation scripts are then re-parsed by our AST dry-run validator before presentation.

### Q5: Why did you choose NVIDIA Nemotron as your reasoning engine?
**Answer**: NVIDIA Nemotron provides state-of-the-art structured reasoning, low inference latency, and enterprise-grade security compliance suitable for sovereign government deployments like NTRO.

### Q6: Can SentinelX operate in an air-gapped, offline environment?
**Answer**: Yes. In our Docker demo profile and offline defense deployments, SentinelX runs with `LocalProvider`, utilizing local AST parsers and in-memory regex compilation without sending any telemetry or configuration data outside the organization.

---

## Category 3: Compliance, Accuracy & Benchmarking

### Q7: Where did your benchmark dataset come from?
**Answer**: We built a version-controlled dataset of 32 synthetic configurations across Cisco IOS/IOS-XE/NX-OS, Juniper Junos, and proprietary Vendor-X NOS, including compliant baselines, multi-violation switches, and edge-case compensating ACL scenarios.

### Q8: Why is compliance precision 85.2% instead of 100%?
**Answer**: In Phase 10, we expanded parser coverage to recognize legacy and unencrypted management syntax across all vendors (such as Junos `services { telnet; }` and Cisco `exec-timeout 0 0` infinite timeouts). This increased our Recall from 70.4% to 85.2% (+14.8%) and F1 Score to 85.2%. In short test snippets lacking explicit remote syslog configurations, missing logging was strictly evaluated, producing an authentic, un-gamed empirical precision of 85.2% with 97.1% line-level evidence coverage.

### Q9: What is your False Positive Rate (FPR) and how is it measured?
**Answer**: Our FPR is 26.7% across strict benchmark scenarios, down from 94.3% in naive baseline keyword scanners. Our Adversarial Verifier achieves 100% elimination of false alarms on scenarios with compensating access lists.

---

## Category 4: The "Teach Once. Audit Forever." Innovation

### Q10: How does the adaptive learning loop work?
**Answer**: When SentinelX encounters an unrecognized proprietary command (e.g., `set xyz-timeout 900` on Vendor-X), it classifies it as an `UnknownPatternCase`. An administrator assigns its meaning (e.g., `management.session_timeout_seconds`) once. The Training Agent compiles this into a deterministic regex pattern in persistent database memory. On all future audits, the parser extracts the value with 1.0 confidence automatically.

### Q11: Can an attacker poison the training memory?
**Answer**: No. Training memory updates are restricted to authenticated administrators with the `ADMIN` role under strict Human-in-the-Loop (HITL) RBAC. Furthermore, proposed regex patterns must pass AST schema validation before persistence.

---

## Category 5: Remediation & Safety

### Q12: Can SentinelX directly modify production network routers?
**Answer**: No. Automatic, unsupervised modification of production infrastructure is a severe operational risk. SentinelX enforces a mandatory Human Approval Gate (`HITL`). The operator reviews the proposed CLI diff, inspects the AST dry-run validation result, and must explicitly approve execution.

### Q13: What happens if an LLM generates a syntax error in remediation?
**Answer**: The generated remediation script is piped into the vendor parser as a dry-run. If the resulting AST still contains security violations or fails syntax parsing, the validation state is flagged as `FAIL`, and the script is blocked from the approval queue.

---

## Category 6: Cryptographic Audit Trail & Blockchain

### Q14: Is SentinelX actually using blockchain?
**Answer**: SentinelX implements a tamper-evident, SHA-256 cryptographic hash-chain ledger (the cryptographic foundation of blockchain). Each step of the audit (Ingestion → Parser → Normalization → Compliance → Risk → Verifier → Remediation → Approval) generates a cryptographically linked block where $H_n = \text{SHA256}(H_{n-1} + \text{Payload})$. Any post-audit tampering of line numbers or findings immediately breaks the chain.

---

## Category 7: Scalability & Performance

### Q15: How does this scale to 10,000 network devices?
**Answer**: Because deterministic AST parsing takes only 0.22 ms (p50), a single worker process can audit over 4,000 configurations per second. For enterprise scaling, our architecture deploys stateless Celery/Redis worker queues horizontally behind a PostgreSQL cluster.

### Q16: What is the cost per audit?
**Answer**: For 90% of standard compliance audits, execution is 100% deterministic (zero LLM token cost). When NVIDIA Nemotron is invoked for adversarial reasoning, average token consumption is ~1,800 tokens ($0.0036 per audit), making enterprise SOC operations highly cost-efficient.

---

## Category 8: Limitations

### Q17: What are the current known limitations?
**Answer**: Rare non-standard proprietary SNMP OID syntax on legacy third-party hardware may initially appear as unknown patterns and require single-shot human mapping in training memory. MVP natively supports Cisco, Juniper, and Vendor-X, with extensible adapters for Arista, Fortinet, and Palo Alto.

---

## Category 9: Difficult Jury Questions & Hard Technical Answers

### Q18: If compliance rules can be deterministic, why do you need AI?
**Answer**: Deterministic rules evaluate extracted boolean or numerical values (e.g., `session_timeout <= 900`), but extracting those values across heterogeneous CLI syntax is non-deterministic when dealing with vendor aliases, dialect drift, and compensating controls. AI provides: (1) semantic hypothesis testing for complex compensating ACLs, (2) automated synthesis of vendor-specific reverse remediation scripts, and (3) intelligent candidate suggestions when an unknown vendor command is encountered.

### Q19: Why not simply use a parser plus a rules engine?
**Answer**: A static parser plus rules engine breaks down the moment a network engineer uploads a configuration from an unsupported vendor, a new NOS firmware revision, or an unusual dialect variation (e.g., NX-OS `feature aaa` vs IOS `aaa new-model`). SentinelX’s adaptive learning loop ("Teach Once. Audit Forever.") allows the system to bridge syntax gaps dynamically without requiring software recompilation or firmware patch releases.

### Q20: How do you know the LLM isn't hallucinating a configuration meaning?
**Answer**: SentinelX enforces a strict deterministic boundary. The LLM is NEVER permitted to write to the normalized AST or output final compliance status directly. Candidate mappings proposed by LLMs or humans must conform to our validated Pydantic schema and are verified against parsed line numbers.

### Q21: What happens when an unknown vendor syntax is malicious?
**Answer**: SentinelX does not execute or evaluate untrusted CLI commands in an active shell. Unrecognized commands are treated as raw text tokens, sanitized for credentials, and presented to an authenticated administrator as an unmapped token. If a command represents a malicious implant or backdoor directive, it is flagged as unrecognized with zero privilege escalation.

### Q22: Can the AI execute network commands?
**Answer**: Absolutely not. SentinelX strictly operates on passive configuration files (read-only audit). All remediation playbooks generated by SentinelX are staged in an approval queue and require explicit, cryptographically signed approval from an authorized Human SecOps Administrator before any deployment.

### Q23: What happens if your learned mapping is wrong?
**Answer**: Mappings stored in training memory can be updated, corrected, or revoked at any time by an administrator via the Training API (`DELETE /api/v1/training/mappings/{id}`). Because all audits are cryptographically hashed and versioned, correcting a mapping simply triggers a clean re-audit.

### Q24: Can an administrator poison the knowledge base?
**Answer**: No. Only authenticated users with the `ADMIN` role can confirm training mappings. Furthermore, training entries are logged in the tamper-evident audit ledger with the administrator’s ID, timestamp, and target vendor scope, ensuring complete accountability.

### Q25: How do you validate a generated remediation?
**Answer**: SentinelX pipes the synthesized remediation CLI diff back through the AST parser and compliance engine as an in-memory dry-run. If the simulated patched configuration still fails any CIS/NIST rule or introduces syntax errors, the validation state is set to `FAIL`, and the script is prevented from entering the approval queue.

### Q26: What does your 85.2% compliance score actually mean?
**Answer**: It means that across 32 heterogeneous real-world and synthetic scenarios containing subtle configuration edge-cases (such as compensating loopback ACLs, unencrypted legacy services, and infinite timeout directives), SentinelX correctly identified 85.2% of all genuine violations while maintaining an 85.2% precision rate, with 97.1% line-level evidence citations.

### Q27: Why isn't compliance precision 100%?
**Answer**: A 100% precision claim on complex multi-vendor CLI benchmarks is almost always the result of overfitting or benchmark manipulation. In SentinelX, we chose strict empirical honesty: short configuration snippets that omit explicit remote logging configurations are evaluated deterministically rather than skipped, producing an authentic 85.2% precision with 97.1% evidence coverage.

### Q28: What happens with a new, unseen vendor?
**Answer**: The Ingestion Agent sanitizes the file, Vendor Identification flags it as `Vendor-X / Unknown NOS`, and the generic AST parser tokenizes the hierarchy. Any recognized standard syntax (like CIDR IP addresses, SSH versions, or port numbers) is extracted, while proprietary keywords are presented to the operator in the "Teach Once" interface to build immediate day-one support.

### Q29: Why should NTRO trust an AI system for cybersecurity?
**Answer**: Because SentinelX does not ask NTRO to trust a "black-box AI". Every finding links directly to 1-indexed configuration line numbers, every compliance decision follows deterministic CIS/NIST logic, every remediation is validated by AST dry-runs, and the entire audit trail is sealed in a tamper-evident SHA-256 cryptographic ledger that can be mathematically verified at any time.
