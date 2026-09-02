# SentinelX Copilot Security & Safety Architecture

SentinelX Copilot is architected specifically for high-security defense environments (NTRO). It adheres to zero-trust design, role-based access control, cryptographic verification, and credential protection.

---

## 1. Security Architecture Principles

### Zero Raw Command Execution
- The Copilot **cannot execute arbitrary shell commands**, CLI scripts, or modify firewall policies directly.
- All proposed fixes must be validated through the deterministic syntax checker and verified for reversibility (`rollback_commands`).
- Human approval is mandatory before any change can leave the staging plane.

### Credential Protection & Data Masking
- Network configurations uploaded by users are scanned by `sanitize_config()`.
- Passwords (`enable secret`, `password 7`), SNMP community strings, private keys, and API tokens are redacted before transmission to the language model.
- The `NVIDIA_API_KEY` remains strictly server-side and is never exposed in browser payloads or frontend bundles.

---

## 2. Role-Based Access Control (RBAC)

Copilot endpoints strictly validate the caller's active role against the `ROLE_PERMISSIONS` policy matrix:

```
[ VIEWER ]
   └─ Read public audit scores, device inventory, rule catalog

[ AUDITOR ]
   └─ Read audit ledgers, verification histories, generate compliance deliverables

[ SOC_ANALYST ]
   └─ Read findings, run sandbox remediation simulation, validate rollbacks

[ SECURITY_ADMIN / APPROVER / CISO ]
   └─ Queue remediation approvals, authorize critical configuration dispatch
```

If an unprivileged user (e.g. `VIEWER`) attempts to invoke `request_human_approval`, the system immediately returns an explicit RBAC denial:
```json
{
  "status": "DENIED",
  "error": "Role 'VIEWER' is not authorized to execute tool 'request_human_approval'."
}
```

---

## 3. Cryptographic Grounding (SHA-256 Ledger)
Answers concerning audit integrity are validated against the cryptographic hash chain:
$$H_i = \text{SHA-256}(H_{i-1} \parallel \text{PayloadHash} \parallel \text{Timestamp} \parallel \text{AgentID} \parallel \text{Version})$$

The Copilot invokes `verify_audit_chain()` and returns mathematical proof of ledger integrity, preventing hallucinated assurances.
