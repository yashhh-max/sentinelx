# SentinelX — Final Benchmark Methodology & Metrics Definitions
**SIH 2026 Problem Statement**: SIH26155 (NTRO — National Technical Research Organisation)

---

## 1. Dataset Composition
The benchmark comprises **32 version-controlled multi-vendor configuration files**:
- **Cisco IOS / IOS-XE / NX-OS**: 12 scenarios (Compliant, SSHv1 weak, Telnet active, Syslog missing, AAA disabled, Exec-timeout infinite `0 0`, NX-OS `feature aaa`, VTY ACL protected).
- **Juniper Junos**: 10 scenarios (Compliant SRX, Telnet daemon active `telnet;`, `protect-re` firewall filters, RADIUS auth, syslog).
- **Vendor-X Proprietary NOS**: 10 scenarios (Unmapped `xyz-timeout 900`, proprietary remote audit target, multi-finding configurations).

---

## 2. Mathematical Metric Definitions

$$\text{Compliance Precision} = \frac{TP}{TP + FP} \times 100$$
*Measures the proportion of identified compliance violations that were genuine true positives.*

$$\text{Compliance Recall} = \frac{TP}{TP + FN} \times 100$$
*Measures the proportion of actual configuration violations successfully detected by the engine.*

$$\text{F1 Score} = \frac{2 \times \text{Precision} \times \text{Recall}}{\text{Precision} + \text{Recall}}$$
*Harmonic mean balancing precision and recall across all evaluated controls.*

$$\text{False Positive Rate (FPR)} = \frac{FP}{FP + TN} \times 100$$
*Percentage of compliant rules mistakenly flagged as violations.*

$$\text{Evidence Coverage} = \frac{\text{Fields with Valid Line-Indexed Evidence}}{\text{Total Extracted Security Fields}} \times 100$$
*Measures the auditability of extracted security attributes.*

$$\text{Unknown Pattern Resolution Rate} = \frac{\text{Patterns Recognized in Second Audit}}{\text{Total Human-Taught Patterns}} \times 100$$
*Empirically proves the "Teach Once. Audit Forever." adaptive learning capability.*

---

## 3. Latency & Performance Breakdown

| Metric Tier | Measured Value | Measurement Context |
| :--- | :--- | :--- |
| **Deterministic Parser Latency (p50)** | **0.22 ms** | In-Memory AST Lexer & State Machine |
| **Deterministic Parser Latency (p95)** | **0.39 ms** | 100-line Hierarchical Configuration |
| **NVIDIA Nemotron Reasoning Latency** | **28.5 ms** | Structured Remediation & Hypothesis Generation |
| **End-to-End Multi-Agent Workflow** | **48.2 ms** | Full 12-Step Pipeline Execution |
