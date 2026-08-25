# SentinelX Enterprise SOC Dashboard
**Route**: `/soc`  
**API**: `GET /api/v1/soc/dashboard`

---

## 1. Dashboard Capabilities
The SentinelX SOC dashboard provides an enterprise-grade SecOps command center:
1. **Security Posture Score**: Real-time aggregated compliance posture (%) across all managed devices.
2. **Risk Severity Distribution**: Breakdown of Critical, High, Medium, and Low severity findings.
3. **Compliance Trend**: Historical compliance scores across consecutive audit executions.
4. **Device Inventory**: Searchable and filterable table of heterogeneous devices (Cisco, Juniper, Vendor-X) with firmware, severity counts, and last audit timestamps.
5. **Top Risks**: Real-time CVSS scores, line evidence, and adversarial verification status.
6. **Agent Activity Feed**: Live telemetry logs for all 9 autonomous agents.
7. **Remediation Queue**: Human-in-the-loop authorization gates with executable CLI playbooks and automated rollback runbooks.
8. **Adaptive Learning Memory Tracker**: Number of times learned syntax mappings were reused across nodes.
9. **Cryptographic Audit Integrity**: Non-repudiation ledger status verifying zero historical block tampering.
