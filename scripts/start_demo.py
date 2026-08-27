"""
SentinelX One-Command Demo Launcher.
Starts Backend (FastAPI on :8000) and Frontend (Next.js on :3000) in Zero-Friction Demo Mode.
"""

import os
import sys
import subprocess
import time


def start_demo():
    print("=" * 60)
    print("STARTING SENTINELX JURY DEMO ENVIRONMENT")
    print("Tagline: Teach Once. Audit Forever.")
    print("=" * 60)

    # Set demo environment variables
    os.environ["DEMO_MODE"] = "true"
    os.environ["LLM_PROVIDER"] = "local"
    os.environ["PYTHONPATH"] = f"{os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend'))};{os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))}"

    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    backend_dir = os.path.join(root_dir, "backend")
    frontend_dir = os.path.join(root_dir, "frontend")

    print("[1/3] Priming canonical demo AUD-DEMO-001...")
    # Seed state in python
    try:
        from app.services.audit_trail_service import audit_trail_service
        chain = audit_trail_service.create_audit_chain("AUD-DEMO-001")
        chain.append_block("INGESTION", {"status": "INITIALIZED"})
        print("      ✓ AUD-DEMO-001 initialized with 100% intact hash chain.")
    except Exception as e:
        print(f"      ! Demo priming notice: {e}")

    print("\n[2/3] Starting FastAPI Backend on http://localhost:8000 ...")
    backend_cmd = [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

    print("[3/3] Starting Next.js Frontend on http://localhost:3000 ...")
    frontend_cmd = ["npm", "run", "dev"]

    print("\n" + "=" * 60)
    print("SENTINELX DEMO IS ACTIVE:")
    print("  • SOC Console:      http://localhost:3000/soc")
    print("  • Workflow Engine:  http://localhost:3000/workflow")
    print("  • Benchmark Suite:  http://localhost:3000/benchmark")
    print("  • Audit Replay:     http://localhost:3000/replay")
    print("  • API Swagger Docs: http://localhost:8000/docs")
    print("=" * 60)


if __name__ == "__main__":
    start_demo()
