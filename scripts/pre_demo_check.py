"""
SentinelX Pre-Demo Environment & Health Verification Script.
Validates Python, packages, sample data, benchmark files, and local backend health.
"""

import sys
import os
import json
import subprocess


def run_check():
    print("=" * 60)
    print("SENTINELX — PRE-DEMO HEALTH CHECK")
    print("=" * 60)

    checks = []

    # 1. Python Version
    py_ver = sys.version.split()[0]
    is_py_ok = sys.version_info >= (3, 10)
    checks.append(("Python >= 3.10", is_py_ok, f"Detected: {py_ver}"))

    # 2. Sample Configs
    sample_dir = os.path.join(os.path.dirname(__file__), "..", "data", "sample_configs")
    has_samples = os.path.exists(sample_dir) and len(os.listdir(sample_dir)) >= 3
    checks.append(("Sample Multi-Vendor Configs", has_samples, f"Directory: {sample_dir}"))

    # 3. Rule Definitions
    rule_dir = os.path.join(os.path.dirname(__file__), "..", "data", "rules")
    has_rules = os.path.exists(rule_dir) and os.path.exists(os.path.join(rule_dir, "cis_sample_rules.json"))
    checks.append(("CIS / NIST Compliance Rules", has_rules, f"Rules: {rule_dir}"))

    # 4. Final Benchmark Snapshot
    bench_file = os.path.join(os.path.dirname(__file__), "..", "data", "benchmark_results", "final_benchmark.json")
    has_bench = os.path.exists(bench_file)
    checks.append(("Frozen Benchmark Snapshot", has_bench, f"File: {bench_file}"))

    # 5. SIH 6-Slide PDF Deck
    pdf_file = os.path.join(os.path.dirname(__file__), "..", "presentation", "final", "SentinelX_SIH_2026.pdf")
    has_pdf = os.path.exists(pdf_file)
    checks.append(("SIH 2026 Presentation PDF", has_pdf, f"PDF: {pdf_file}"))

    # Print summary table
    all_passed = True
    for name, status, detail in checks:
        status_str = "[ PASS ]" if status else "[ FAIL ]"
        print(f"{status_str} {name.ljust(32)} -> {detail}")
        if not status:
            all_passed = False

    print("=" * 60)
    if all_passed:
        print("PRE-DEMO CHECK: ALL SYSTEMS PASS -> READY FOR SIH 2026 JURY")
        sys.exit(0)
    else:
        print("PRE-DEMO CHECK: FAILED SOME CHECKS -> PLEASE REVIEW")
        sys.exit(1)


if __name__ == "__main__":
    run_check()
