# SentinelX — Phase 5: Contextual Risk Analysis & Adversarial Verification
**SIH 2026 — Problem Statement ID**: SIH26155 (NTRO)

---

## 1. Overview & Architectural Purpose
Phase 5 introduces the advanced contextual intelligence and false-positive elimination layers for SentinelX:
- **`RiskAgent`**: Computes explainable, CVSS-aligned risk scores based on raw severity, asset exposure (INTERNET_FACING, DMZ, INTERNAL), asset criticality (CRITICAL, HIGH, MEDIUM, LOW), and business impact.
- **`AdversarialVerifierAgent` (Core Innovation)**: An autonomous agent specifically designed to **TRY TO PROVE THE FINDING WRONG** by discovering compensating controls (access-class ACLs, management VRFs, local logging buffers, password encryption), surrounding context, and device roles.

---

## 2. Adversarial Verification Verdicts

Every non-compliant finding identified by the deterministic compliance engine is challenged with counter-hypotheses:

| Verdict | Definition | Action |
| :--- | :--- | :--- |
| **`CONFIRMED`** | No compensating controls or mitigations found; non-compliance is genuine. | Immediate remediation required |
| **`LIKELY_TRUE`** | High likelihood of non-compliance, partial mitigation observed. | Remediation recommended |
| **`LIKELY_FALSE`** | Compensating control effectively neutralizes the risk (potential false positive). | Flagged for audit defense |
| **`REQUIRES_HUMAN_REVIEW`** | Ambiguous context requires SecOps administrator approval. | Routed to HITL Review Queue |

---

## 3. Risk Calculation Model

$$\text{Final Risk Score} = \min\left(10.0, \text{Base Severity Weight} \times \text{Exposure Multiplier} \times \text{Asset Criticality Multiplier}\right)$$

### Multipliers:
- **Base Severity**: CRITICAL: `8.5`, HIGH: `7.0`, MEDIUM: `5.0`, LOW: `2.5`
- **Exposure**: INTERNET_FACING: `1.15x`, DMZ: `1.05x`, INTERNAL: `0.90x`, MANAGEMENT_ONLY: `0.80x`
- **Asset Criticality**: CRITICAL: `1.10x`, HIGH: `1.00x`, MEDIUM: `0.85x`, LOW: `0.70x`

---

## 4. Verification & Test Metrics
- **Pytest Suite**: **44 / 44 tests passed** (100% pass rate).
- **Next.js Production Build**: **Compiled successfully** with zero errors.
