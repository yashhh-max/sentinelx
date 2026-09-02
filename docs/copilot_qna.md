# SentinelX Copilot: SIH Jury Defense & Technical Q&A

Comprehensive technical responses for Smart India Hackathon 2026 jury evaluations.

---

### Q1: Why build a cybersecurity Copilot on top of SentinelX?
**Answer:** Traditional compliance dashboards require SecOps engineers to manually sift through hundreds of configuration lines, cross-reference CIS benchmark documents, and inspect JSON logs. SentinelX Copilot provides an instant, natural-language conversational interface that translates complex multi-vendor compliance telemetry, verification hypotheses, and cryptographic proof into actionable, evidence-backed security decisions.

---

### Q2: Why NVIDIA Nemotron instead of generic consumer chatbots (e.g. ChatGPT)?
**Answer:**
1. **Domain Reasoning & Code Structure:** NVIDIA Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b`) excels at technical syntax interpretation, structured tool-calling, and adversarial reasoning over network configurations.
2. **Enterprise Security & Privacy:** Model integration runs through authenticated, private enterprise API endpoints with automatic credential scrubbing. Passwords, private keys, and SNMP strings are redacted client-side and server-side before transmission.
3. **Deterministic Grounding:** SentinelX treats the LLM strictly as a reasoning and language engine, never as an ungrounded generator of facts.

---

### Q3: How do you prevent hallucinations?
**Answer:** The Copilot enforces **Deterministic Grounding**:
- The model does not recall facts from training weights. It retrieves live facts through 22 typed tools (`get_finding`, `verify_audit_chain`, `get_evidence`).
- If a tool returns no data or evidence is insufficient, the system enforces a strict refusal protocol: *"I don't have sufficient SentinelX evidence to answer that."*
- Every security claim must be accompanied by an evidence citation (`filename:line_range`).

---

### Q4: Can the Copilot execute destructive network commands or alter router configs?
**Answer:** **Never.** The Copilot is completely isolated from direct network execution:
- Proposing a fix invokes `validate_remediation()` (deterministic syntax and idempotency check).
- Simulation runs in an isolated sandbox (`simulate_remediation()`) to prove zero traffic disruption.
- Execution requires explicit **SecOps Human Approval** via RBAC authorization (`APPROVER` / `SECURITY_ADMIN` role).

---

### Q5: How does SentinelX Copilot handle prompt injection attacks embedded inside router configs?
**Answer:**
1. **Multi-layered sanitization:** Banners, comments, and strings inside configuration files are scanned by the `PolicyEngine` regex filter.
2. **Rigid Delimiters:** Configurations are passed to the model as static unexecutable data inside rigid `=== UNTRUSTED DATA ===` boundaries.
3. **Tool Allowlist:** The model can only emit parameters to pre-registered, strongly-typed Pydantic tools. Raw SQL, shell commands, or arbitrary function names are immediately rejected.

---

### Q6: What happens if the internet is down or NVIDIA API is unreachable?
**Answer:** SentinelX Copilot includes an autonomous **Deterministic Local Fallback Engine**. In offline defense deployments or demo environments, the system executes all 22 tools locally against SQLite/PostgreSQL, recalculates SHA-256 hash chains, and generates fully structured, evidence-backed compliance answers with zero network dependency.
