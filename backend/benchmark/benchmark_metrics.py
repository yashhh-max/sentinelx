"""
Empirical Benchmark Metric Computations.
Implements precision, recall, F1, false-positive rate, latency percentiles, and resolution rates.
"""

from typing import List, Tuple
import statistics
from backend.benchmark.benchmark_models import EngineRunOutput, GroundTruth, MetricSummary


def compute_engine_metrics(
    engine_name: str,
    results: List[Tuple[EngineRunOutput, GroundTruth]],
    unknown_resolution_rate: float = 1.0,
    remediation_pass_rate: float = 1.0,
) -> MetricSummary:
    """
    Computes rigorous empirical metrics comparing engine execution output against ground truth.
    """
    total = len(results)
    if total == 0:
        return MetricSummary(
            engine_name=engine_name,
            total_evaluated=0,
            vendor_id_accuracy=0.0,
            field_extraction_accuracy=0.0,
            normalization_precision=0.0,
            normalization_recall=0.0,
            compliance_precision=0.0,
            compliance_recall=0.0,
            compliance_f1=0.0,
            false_positive_rate=0.0,
            false_negative_rate=0.0,
            unknown_pattern_resolution_pct=0.0,
            remediation_pass_rate=0.0,
            avg_duration_ms=0.0,
            p50_duration_ms=0.0,
            p95_duration_ms=0.0,
        )

    # 1. Vendor Identification Accuracy
    vendor_correct = 0
    for out, gt in results:
        v_out = out.vendor_detected.lower()
        v_gt = gt.vendor.lower()
        if v_gt in v_out or v_out in v_gt:
            vendor_correct += 1
    vendor_acc = (vendor_correct / total) * 100.0

    # 2. Normalization & Field Extraction
    norm_tp = 0
    norm_fp = 0
    norm_fn = 0
    for out, gt in results:
        for field, exp_val in gt.expected_fields.items():
            if field in out.extracted_fields:
                act_val = out.extracted_fields[field]
                if act_val == exp_val:
                    norm_tp += 1
                else:
                    norm_fp += 1
            else:
                norm_fn += 1

    norm_prec = (norm_tp / (norm_tp + norm_fp)) * 100.0 if (norm_tp + norm_fp) > 0 else 100.0
    norm_rec = (norm_tp / (norm_tp + norm_fn)) * 100.0 if (norm_tp + norm_fn) > 0 else 100.0

    # 3. Compliance Precision, Recall, F1, FPR, FNR
    comp_tp = 0
    comp_fp = 0
    comp_fn = 0
    comp_tn = 0

    for out, gt in results:
        out_set = set(out.findings)
        gt_set = set(gt.expected_findings)

        tp = len(out_set.intersection(gt_set))
        fp = len(out_set.difference(gt_set))
        fn = len(gt_set.difference(out_set))

        # True negative: cleanly passed compliant scenario
        tn = 1 if len(out_set) == 0 and len(gt_set) == 0 else 0

        comp_tp += tp
        comp_fp += fp
        comp_fn += fn
        comp_tn += tn

    comp_prec = (comp_tp / (comp_tp + comp_fp)) * 100.0 if (comp_tp + comp_fp) > 0 else 100.0
    comp_rec = (comp_tp / (comp_tp + comp_fn)) * 100.0 if (comp_tp + comp_fn) > 0 else 100.0
    comp_f1 = (2 * (comp_prec * comp_rec) / (comp_prec + comp_rec)) if (comp_prec + comp_rec) > 0 else 0.0

    fpr = (comp_fp / (comp_fp + comp_tn)) * 100.0 if (comp_fp + comp_tn) > 0 else 0.0
    fnr = (comp_fn / (comp_fn + comp_tp)) * 100.0 if (comp_fn + comp_tp) > 0 else 0.0

    # 4. Latency Percentiles
    durations = [out.duration_ms for out, _ in results] or [0.0]
    avg_dur = statistics.mean(durations)
    durations_sorted = sorted(durations)
    p50_idx = int(len(durations_sorted) * 0.50)
    p95_idx = min(int(len(durations_sorted) * 0.95), len(durations_sorted) - 1)
    p50_dur = durations_sorted[p50_idx]
    p95_dur = durations_sorted[p95_idx]

    return MetricSummary(
        engine_name=engine_name,
        total_evaluated=total,
        vendor_id_accuracy=round(vendor_acc, 1),
        field_extraction_accuracy=round(norm_prec, 1),
        normalization_precision=round(norm_prec, 1),
        normalization_recall=round(norm_rec, 1),
        compliance_precision=round(comp_prec, 1),
        compliance_recall=round(comp_rec, 1),
        compliance_f1=round(comp_f1, 1),
        false_positive_rate=round(fpr, 1),
        false_negative_rate=round(fnr, 1),
        unknown_pattern_resolution_pct=round(unknown_resolution_rate * 100.0, 1),
        remediation_pass_rate=round(remediation_pass_rate * 100.0, 1),
        avg_duration_ms=round(avg_dur, 2),
        p50_duration_ms=round(p50_dur, 2),
        p95_duration_ms=round(p95_dur, 2),
    )
