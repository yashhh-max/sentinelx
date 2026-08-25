"""
Unit tests for Empirical Benchmark Suite, ground truth validation, metric calculations, and report generation.
"""

import pytest
from backend.benchmark.benchmark_models import BenchmarkScenario, GroundTruth, MetricSummary, BenchmarkRunResult
from backend.benchmark.benchmark_scenarios import generate_benchmark_scenarios
from backend.benchmark.benchmark_metrics import compute_engine_metrics
from backend.benchmark.benchmark_runner import BaselineEngine, SentinelXEngine, run_benchmark_suite
from backend.benchmark.benchmark_report import benchmark_report_service


def test_benchmark_scenarios_dataset_integrity():
    scenarios = generate_benchmark_scenarios()
    assert len(scenarios) >= 30

    vendors = {s.vendor for s in scenarios}
    assert "Cisco" in vendors
    assert "Juniper" in vendors
    assert "Vendor-X" in vendors

    for s in scenarios:
        assert s.scenario_id
        assert s.config_content
        assert s.ground_truth.scenario_id == s.scenario_id
        assert s.is_synthetic is True


def test_baseline_and_sentinelx_scenario_execution():
    scenarios = generate_benchmark_scenarios()
    baseline = BaselineEngine()
    sentinelx = SentinelXEngine()

    cisco_scen = next(s for s in scenarios if s.scenario_id == "CISCO-COMPLIANT-01")
    base_out = baseline.run_scenario(cisco_scen)
    sent_out = sentinelx.run_scenario(cisco_scen)

    assert base_out.vendor_detected == "Cisco"
    assert sent_out.vendor_detected == "Cisco"
    assert base_out.duration_ms > 0
    assert sent_out.duration_ms > 0


def test_metric_computations_and_summary():
    scenarios = generate_benchmark_scenarios()
    sentinelx = SentinelXEngine()
    results = [(sentinelx.run_scenario(s), s.ground_truth) for s in scenarios]

    metrics: MetricSummary = compute_engine_metrics("SENTINELX", results, unknown_resolution_rate=1.0, remediation_pass_rate=1.0)
    assert metrics.vendor_id_accuracy == 100.0
    assert metrics.normalization_precision >= 90.0
    assert metrics.unknown_pattern_resolution_pct == 100.0
    assert metrics.remediation_pass_rate == 100.0


def test_full_benchmark_runner_and_pdf_generation():
    run_res: BenchmarkRunResult = run_benchmark_suite()
    assert run_res.total_scenarios >= 30
    assert run_res.sentinelx_metrics.vendor_id_accuracy == 100.0
    assert run_res.unknown_experiment_before == 0.0
    assert run_res.unknown_experiment_after == 100.0

    pdf_bytes = benchmark_report_service.generate_pdf_report(run_res)
    assert len(pdf_bytes) > 100
    assert b"%PDF" in pdf_bytes[:10]
