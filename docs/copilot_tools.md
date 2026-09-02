# SentinelX Copilot Tool Catalog

SentinelX Copilot operates via a registered allowlist of **22 discrete tools** divided into **Read-Only Evidence Tools** and **Controlled Action Tools**.

---

## 1. Read-Only Tools (18 Tools)

| Tool Name | Parameters | Purpose | RBAC Roles Allowed |
| :--- | :--- | :--- | :--- |
| `search_audits` | `query`, `status`, `vendor`, `limit` | Searches audit records by keyword or status | All Roles |
| `get_audit` | `audit_id` | Retrieves comprehensive audit metadata and scores | All Roles |
| `get_findings` | `audit_id`, `severity`, `status`, `limit` | Queries non-compliant findings by severity | All Roles |
| `get_finding` | `finding_id`, `audit_id` | Retrieves full finding breakdown, line numbers, and verifier reasoning | All Roles |
| `get_device` | `device_id`, `hostname` | Fetches device hardware, OS, vendor, and criticality | All Roles |
| `get_devices` | `vendor`, `environment`, `limit` | Retrieves fleet inventory with posture ranking | All Roles |
| `get_risk_assessment` | `audit_id`, `device_id` | Retrieves CVSS risk scores, posture, and blast radius | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `get_compliance_result`| `audit_id`, `framework` | Retrieves CIS/NIST compliance score and rule metrics | All Roles |
| `get_evidence` | `audit_id`, `finding_id`, `evidence_ref` | Retrieves verbatim source configuration lines | All Roles |
| `get_workflow` | `audit_id` | Fetches 12-stage multi-agent pipeline execution graph | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `get_agent_run` | `audit_id`, `agent_name` | Fetches individual agent execution telemetry & decision | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `get_learned_mappings`| `vendor`, `target_field` | Fetches adaptive learning memory ("Teach Once. Audit Forever.") | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `get_remediation_plan`| `finding_id`, `audit_id` | Retrieves vendor CLI remediation runbook and reversibility | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `get_validation_result`| `finding_id`, `audit_id` | Fetches deterministic syntax check & zero-traffic-drop test | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `get_approval` | `finding_id`, `audit_id` | Retrieves human approval status for proposed change | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `verify_audit_chain` | `audit_id` | Cryptographically recalculates SHA-256 block hash chain | All Roles |
| `get_report` | `audit_id`, `report_type` | Retrieves executive PDF/JSON report status & URLs | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `get_benchmark_summary`| *(none)* | Retrieves empirical benchmark accuracy metrics | All Roles |

---

## 2. Controlled Action Tools (4 Tools)

Action tools are strictly isolated from execution. They stage, validate, simulate, or queue operations for human review.

| Tool Name | Parameters | Purpose | Required Role |
| :--- | :--- | :--- | :--- |
| `simulate_remediation` | `finding_id`, `audit_id` | Simulates remediation in sandbox to test zero traffic drop | `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `validate_remediation` | `finding_id`, `audit_id` | Runs formal syntax and idempotency validation | `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `request_human_approval`| `finding_id`, `audit_id`, `notes` | Queues remediation for authorized human approval | `SECURITY_ADMIN`, `APPROVER`, `CISO` |
| `generate_report` | `audit_id`, `format` | Triggers executive PDF/JSON deliverable compilation | `AUDITOR`, `SOC_ANALYST`, `SECURITY_ADMIN`, `APPROVER`, `CISO` |

---

## 3. Tool Loop & Rate Limits
- **Maximum Tool Invocations per Turn:** 10 calls.
- **Maximum Duplicate Invocations:** 2 calls (halts runaway recursive execution).
- **Execution Logging:** Every tool call records duration, arguments hash, status (`SUCCESS`, `FAILED`, `DENIED`), and stores an immutable audit trace.
