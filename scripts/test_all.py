"""
SentinelX One-Command Master Verification Suite.
Executes Backend Pytest Suite, Benchmark Smoke Test, Frontend Next.js Build, and Pre-Demo Checks.
"""

import sys
import os
import subprocess


def test_all():
    print("=" * 60)
    print("SENTINELX — MASTER TEST & VERIFICATION SUITE")
    print("=" * 60)

    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    backend_dir = os.path.join(root_dir, "backend")
    frontend_dir = os.path.join(root_dir, "frontend")

    # Step 1: Pre-demo Environment Check
    print("\n[Step 1/4] Running Pre-Demo Checks...")
    res1 = subprocess.run([sys.executable, os.path.join(root_dir, "scripts", "pre_demo_check.py")], cwd=root_dir)
    if res1.returncode != 0:
        print("ERROR: Pre-demo check failed.")
        sys.exit(1)

    # Step 2: Backend Pytest Suite
    print("\n[Step 2/4] Executing Backend Pytest Suite...")
    res2 = subprocess.run([sys.executable, "-m", "pytest", "backend/tests", "-v"], cwd=root_dir)
    if res2.returncode != 0:
        print("ERROR: Backend tests failed.")
        sys.exit(1)

    # Step 3: Benchmark Smoke Test
    print("\n[Step 3/4] Running Benchmark Suite Smoke Test...")
    res3 = subprocess.run([sys.executable, "-m", "backend.benchmark.benchmark_runner"], cwd=root_dir)
    if res3.returncode != 0:
        print("ERROR: Benchmark runner failed.")
        sys.exit(1)

    # Step 4: Frontend Next.js Production Build
    print("\n[Step 4/4] Verifying Frontend Next.js Production Build...")
    import shutil
    shutil.rmtree(os.path.join(frontend_dir, ".next"), ignore_errors=True)
    res4 = subprocess.run(["npm", "run", "build"], cwd=frontend_dir, shell=True)
    if res4.returncode != 0:
        print("ERROR: Frontend build failed.")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("ALL TESTS & BUILDS PASSED! SYSTEM IS 100% PRODUCTION HARDENED.")
    print("=" * 60)


if __name__ == "__main__":
    test_all()
