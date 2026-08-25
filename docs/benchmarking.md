# SentinelX Empirical Benchmarking Methodology & Ground Truth
**SIH 2026 — Problem Statement**: SIH26155

---

## 1. Dataset Composition
The benchmark suite is located in `backend/benchmark/` and consists of **32 synthetic configurations**:
- **12 Cisco IOS / IOS-XE / NX-OS configurations**: Hardened routers, legacy Telnet, SSH v1, compensating ACLs, AAA models, syslog servers, exec-timeouts.
- **10 Juniper Junos configurations**: Hardened SRX firewalls, active Telnet daemons, SSH v1, protect-re filters, remote syslogs.
- **10 Unknown Vendor X configurations**: Unmapped `xyz-timeout` commands, proprietary telnet daemons, remote audit targets.

---

## 2. Benchmark Execution Command
To reproduce the empirical benchmark results:
```bash
python -m backend.benchmark.benchmark_runner
```
Output artifacts generated:
- `data/benchmark_results/benchmark_latest_summary.json`
- `data/benchmark_results/benchmark_report_<run_id>.pdf`

---

## 3. Ground Truth Definitions
Ground truth expectations are version-controlled in `backend/benchmark/benchmark_scenarios.py` across:
- `expected_fields`: Dotted key-value pairs (`management.ssh.version: 2`)
- `expected_findings`: Explicit CIS rule identifiers (`CIS-TELNET-002`, `CIS-SSH-001`, `CIS-LOG-003`, `CIS-AUTH-004`, `CIS-MGMT-005`)
- `expected_verifier_result`: `CONFIRMED` vs `LIKELY_FALSE`
- `expected_unknown_patterns`: List of expected unmapped directives
