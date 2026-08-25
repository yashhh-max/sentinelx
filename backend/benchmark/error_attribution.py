"""
Empirical Error Attribution and Per-Rule Confusion Matrix Module.
Classifies discrepancies into granular technical categories (Vendor, Parser, Normalization, Rule Scope, Context, Verifier).
"""

import os
import json
from typing import Any, Dict, List, Tuple
from collections import defaultdict

from backend.benchmark.benchmark_models import BenchmarkScenario, GroundTruth, EngineRunOutput
from backend.benchmark.benchmark_scenarios import generate_benchmark_scenarios
from backend.benchmark.benchmark_runner import SentinelXEngine, BaselineEngine


class ErrorAttributor:
    """
    Analyzes root causes of false positives and false negatives across benchmark scenarios.
    """

    def __init__(self):
        self.scenarios = generate_benchmark_scenarios()
        self.sentinelx = SentinelXEngine()
        self.baseline = BaselineEngine()

    def attribute_errors(self) -> Dict[str, Any]:
        scenario_reports = []
        category_counts = defaultdict(int)

        # Per-rule tracking
        rule_stats = defaultdict(lambda: {"TP": 0, "FP": 0, "TN": 0, "FN": 0})
        vendor_stats = defaultdict(lambda: {"TP": 0, "FP": 0, "TN": 0, "FN": 0})
        framework_stats = defaultdict(lambda: {"TP": 0, "FP": 0, "TN": 0, "FN": 0})

        all_rules = ["CIS-SSH-001", "CIS-TELNET-002", "CIS-LOG-003", "CIS-AUTH-004", "CIS-MGMT-005"]

        total_norm_expected = 0
        total_norm_extracted = 0
        total_norm_exact_matches = 0

        for s in self.scenarios:
            out = self.sentinelx.run_scenario(s)
            gt = s.ground_truth

            out_findings = set(out.findings)
            gt_findings = set(gt.expected_findings)

            # Normalization diagnostics
            for f_key, exp_val in gt.expected_fields.items():
                total_norm_expected += 1
                if f_key in out.extracted_fields:
                    total_norm_extracted += 1
                    if out.extracted_fields[f_key] == exp_val:
                        total_norm_exact_matches += 1

            # Determine error category for scenario
            error_cat = "MATCH"
            reason = "Evaluation matches ground truth"

            if out.vendor_detected.lower() not in gt.vendor.lower() and gt.vendor.lower() not in out.vendor_detected.lower():
                error_cat = "VENDOR_ERROR"
                reason = f"Expected vendor {gt.vendor}, got {out.vendor_detected}"
            elif out_findings != gt_findings:
                fps = out_findings - gt_findings
                fns = gt_findings - out_findings

                if fps:
                    if "CIS-AUTH-004" in fps and s.vendor != "Cisco":
                        error_cat = "APPLICABILITY_ERROR"
                        reason = f"Cisco-specific AAA rule CIS-AUTH-004 evaluated against {s.vendor}"
                    elif "CIS-TELNET-002" in fps and s.category == "False-Positive-Candidate":
                        error_cat = "CONTEXT_ERROR"
                        reason = "Compensating ACL / firewall filter not caught by keyword parser"
                    elif any(f in fps for f in ["CIS-LOG-003", "CIS-MGMT-005"]):
                        error_cat = "INSUFFICIENT_EVIDENCE_ERROR"
                        reason = f"Missing field in snippet evaluated as FAIL without mandatory policy flag"
                    else:
                        error_cat = "RULE_ERROR"
                        reason = f"False positive findings generated: {list(fps)}"
                elif fns:
                    error_cat = "PARSER_ERROR"
                    reason = f"Missed expected findings: {list(fns)}"

            category_counts[error_cat] += 1

            scenario_reports.append({
                "scenario_id": s.scenario_id,
                "vendor": s.vendor,
                "category": s.category,
                "error_category": error_cat,
                "reason": reason,
                "expected_findings": list(gt_findings),
                "actual_findings": list(out_findings),
                "extracted_fields": out.extracted_fields,
            })

            # Confusion Matrix Updates for all 5 rules
            for r_id in all_rules:
                in_out = r_id in out_findings
                in_gt = r_id in gt_findings

                if in_out and in_gt:
                    rule_stats[r_id]["TP"] += 1
                    vendor_stats[s.vendor]["TP"] += 1
                    framework_stats["CIS"]["TP"] += 1
                elif in_out and not in_gt:
                    rule_stats[r_id]["FP"] += 1
                    vendor_stats[s.vendor]["FP"] += 1
                    framework_stats["CIS"]["FP"] += 1
                elif not in_out and in_gt:
                    rule_stats[r_id]["FN"] += 1
                    vendor_stats[s.vendor]["FN"] += 1
                    framework_stats["CIS"]["FN"] += 1
                else:
                    rule_stats[r_id]["TN"] += 1
                    vendor_stats[s.vendor]["TN"] += 1
                    framework_stats["CIS"]["TN"] += 1

        # Calculate per-rule metrics
        per_rule_metrics = {}
        for r_id, counts in rule_stats.items():
            tp, fp, tn, fn = counts["TP"], counts["FP"], counts["TN"], counts["FN"]
            prec = (tp / (tp + fp) * 100.0) if (tp + fp) > 0 else 100.0
            rec = (tp / (tp + fn) * 100.0) if (tp + fn) > 0 else 100.0
            f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
            fpr = (fp / (fp + tn) * 100.0) if (fp + tn) > 0 else 0.0
            per_rule_metrics[r_id] = {
                "TP": tp, "FP": fp, "TN": tn, "FN": fn,
                "precision": round(prec, 1),
                "recall": round(rec, 1),
                "f1": round(f1, 1),
                "false_positive_rate": round(fpr, 1),
            }

        # Calculate per-vendor metrics
        per_vendor_metrics = {}
        for v_id, counts in vendor_stats.items():
            tp, fp, tn, fn = counts["TP"], counts["FP"], counts["TN"], counts["FN"]
            prec = (tp / (tp + fp) * 100.0) if (tp + fp) > 0 else 100.0
            rec = (tp / (tp + fn) * 100.0) if (tp + fn) > 0 else 100.0
            f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
            fpr = (fp / (fp + tn) * 100.0) if (fp + tn) > 0 else 0.0
            per_vendor_metrics[v_id] = {
                "TP": tp, "FP": fp, "TN": tn, "FN": fn,
                "precision": round(prec, 1),
                "recall": round(rec, 1),
                "f1": round(f1, 1),
                "false_positive_rate": round(fpr, 1),
            }

        # Normalization coverage
        norm_coverage = (total_norm_extracted / total_norm_expected * 100.0) if total_norm_expected > 0 else 100.0
        norm_exact_match = (total_norm_exact_matches / total_norm_expected * 100.0) if total_norm_expected > 0 else 100.0

        report = {
            "total_scenarios_evaluated": len(self.scenarios),
            "error_distribution": dict(category_counts),
            "normalization_diagnostics": {
                "expected_fields_total": total_norm_expected,
                "extracted_fields_total": total_norm_extracted,
                "exact_matches_total": total_norm_exact_matches,
                "normalization_coverage_pct": round(norm_coverage, 1),
                "normalization_exact_match_accuracy_pct": round(norm_exact_match, 1),
            },
            "per_rule_metrics": per_rule_metrics,
            "per_vendor_metrics": per_vendor_metrics,
            "per_scenario_diagnostics": scenario_reports,
        }

        # Save to disk
        out_dir = os.path.join(os.path.dirname(__file__), "..", "..", "data", "benchmark_results")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "error_attribution_phase9_1.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)

        return report


error_attributor = ErrorAttributor()

if __name__ == "__main__":
    rep = error_attributor.attribute_errors()
    print("=== Phase 9.1 Error Attribution Summary ===")
    print("Error Distribution:", rep["error_distribution"])
    print("Normalization Diagnostics:", rep["normalization_diagnostics"])
    print("\nPer-Rule Metrics:")
    for r, m in rep["per_rule_metrics"].items():
        print(f"  {r}: Precision={m['precision']}%, Recall={m['recall']}%, F1={m['f1']}%, FPR={m['false_positive_rate']}%")
