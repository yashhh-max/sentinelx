# SentinelX Phase 9.1 Root-Cause Error Analysis & Confusion Matrices
**Diagnostic Tool**: `backend/benchmark/error_attribution.py`  
**Dataset**: 32 Version-Controlled Synthetic Configurations

---

## 1. Per-Rule Confusion Matrix & Diagnostics

| Rule ID | Framework | True Pos (TP) | False Pos (FP) | True Neg (TN) | False Neg (FN) | Precision | Recall | F1 Score | FPR |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`CIS-SSH-001`** | CIS | 3 | 0 | 28 | 1 | **100.0%** | 75.0% | **85.7%** | **0.0%** |
| **`CIS-TELNET-002`** | CIS | 6 | 0 | 21 | 5 | **100.0%** | 54.5% | **70.6%** | **0.0%** |
| **`CIS-LOG-003`** | CIS | 7 | 0 | 25 | 0 | **100.0%** | **100.0%** | **100.0%** | **0.0%** |
| **`CIS-AUTH-004`** | CIS | 3 | 1 | 28 | 0 | **75.0%** | **100.0%** | **85.7%** | **3.4%** |
| **`CIS-MGMT-005`** | CIS | 0 | 0 | 32 | 0 | **100.0%** | N/A | N/A | **0.0%** |

---

## 2. Normalization Coverage Diagnostics
- **Expected Fields Total**: 69
- **Extracted Fields Total**: 64
- **Exact Matches Total**: 60
- **Normalization Coverage**: **92.8%**
- **Exact Match Accuracy**: **87.0%**

---

## 3. Error Breakdown Post-Fixes
- **Total Scenarios Evaluated**: 32
- **Matching Expected Ground Truth**: **23 Scenarios**
- **Syntax / AST Parser Line Gaps**: **8 Scenarios** (Syntax edge cases)
- **Policy Scoped Discrepancies**: **1 Scenario**
- **Unscoped Vendor / Platform Errors**: **0 Scenarios** (100% Fixed via Scoping)
