# SentinelX End-to-End Workflow Replay Engine
**Route**: `/replay`  
**API**: `GET /api/v1/audits/{audit_id}/replay`

---

## 1. 12-Step Deterministic Execution Pipeline
The Audit Replay engine provides full non-repudiation playback for SIH judges across 12 sequential milestones:
1. **`UPLOAD`**: Configuration file ingestion and SHA-256 fingerprinting.
2. **`INGESTION`**: Automated credential redaction and sensitive token masking.
3. **`VENDOR_IDENTIFICATION`**: Exact token signature detection (Cisco / Juniper / Vendor-X).
4. **`PARSING`**: Deterministic Abstract Syntax Tree (AST) construction with line indices.
5. **`NORMALIZATION`**: Schema mapping into canonical dotted taxonomy (`management.ssh.version`).
6. **`COMPLIANCE`**: Deterministic rule evaluation against CIS & NIST SP 800-53 standards.
7. **`RISK`**: CVSS 0.0–10.0 risk calculation with contextual network topology weighting.
8. **`VERIFIER`**: Adversarial hypothesis counter-challenge (detects compensating ACLs/filters).
9. **`REMEDIATION`**: Zero-risk reversible CLI playbook and rollback command generation.
10. **`VALIDATION`**: AST dry-run simulation guaranteeing non-disruptive remediation.
11. **`APPROVAL`**: SecOps digital signature and Human-in-the-Loop authorization gate.
12. **`REPORTING_AND_AUDIT_TRAIL`**: Sealing the 8-block SHA-256 hash ledger and generating CISO Briefing PDF.

---

## 2. Interactive Controls
- **`[ PLAY ]` / `[ PAUSE ]`**: Real-time automated progression through milestones.
- **`[ SPEED 0.5x / 1x / 2x ]`**: Playback rate adjustment.
- **`[ PREVIOUS ]` / `[ NEXT ]`**: Step-by-step milestone stepping.
- **`[ RESET DEMO ]`**: Clears demo cache while preserving schemas and configurations.
