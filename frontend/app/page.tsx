"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import { 
  ShieldCheck, 
  GitFork, 
  Cpu, 
  FileCode2, 
  Database, 
  CheckCircle2, 
  Layers, 
  ArrowRight,
  Sparkles,
  Lock,
  Radio,
  Server
} from "lucide-react";
import { fetchHealth, fetchSampleConfigs } from "@/lib/api";
import { HealthStatus, SampleConfigMeta } from "@/lib/types";

export default function Home() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [samples, setSamples] = useState<SampleConfigMeta[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [h, s] = await Promise.all([
          fetchHealth().catch(() => null),
          fetchSampleConfigs().catch(() => []),
        ]);
        setHealth(h);
        setSamples(s);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  return (
    <div className="flex-1 max-w-7xl mx-auto px-6 py-10 space-y-12">
      {/* Hero Section */}
      <div className="relative rounded-2xl bg-gradient-to-b from-soc-panel to-soc-bg border border-soc-border p-8 sm:p-12 overflow-hidden shadow-2xl">
        <div className="absolute top-0 right-0 -mr-20 -mt-20 w-96 h-96 rounded-full bg-cyan-500/10 blur-3xl pointer-events-none" />
        <div className="relative z-10 max-w-3xl space-y-6">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-cyan-950/80 border border-cyan-500/40 text-cyan-400 text-xs font-mono font-medium">
            <Sparkles className="w-3.5 h-3.5" />
            <span>SIH 2026 — Problem SIH26155 | NTRO</span>
          </div>

          <h1 className="text-4xl sm:text-5xl font-extrabold text-white tracking-tight leading-tight">
            AI-Driven Multi-Vendor Network Security Compliance Auditor
          </h1>

          <p className="text-xl font-medium text-cyan-300 font-mono">
            &ldquo;Teach Once. Audit Forever.&rdquo;
          </p>

          <p className="text-slate-300 text-base sm:text-lg leading-relaxed">
            SentinelX audits heterogeneous network configurations across Cisco, Juniper, and proprietary architectures. By translating vendor-specific syntax into a vendor-neutral schema, SentinelX enforces deterministic compliance, executes adversarial verification, generates remediation, and learns unknown syntax without backend redeployment.
          </p>

          <div className="flex flex-wrap gap-4 pt-2">
            <Link
              href="/workflow"
              className="inline-flex items-center space-x-2 px-6 py-3.5 rounded-xl bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold text-sm shadow-lg shadow-cyan-500/25 transition-all transform hover:-translate-y-0.5"
            >
              <GitFork className="w-4 h-4" />
              <span>Launch Workflow Visualizer</span>
              <ArrowRight className="w-4 h-4 ml-1" />
            </Link>
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center space-x-2 px-6 py-3.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-700 font-semibold text-sm transition-all"
            >
              <Server className="w-4 h-4 text-cyan-400" />
              <span>FastAPI Backend Docs</span>
            </a>
          </div>
        </div>
      </div>

      {/* System & Telemetry Status Bar */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="p-4 rounded-xl bg-soc-panel border border-soc-border space-y-1">
          <div className="text-xs font-mono text-slate-400">System Status</div>
          <div className="text-lg font-bold text-emerald-400 flex items-center space-x-2">
            <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse"></span>
            <span>{health ? health.status.toUpperCase() : "CHECKING..."}</span>
          </div>
          <div className="text-[11px] font-mono text-slate-500">FastAPI Async Core v1.0.0-alpha</div>
        </div>

        <div className="p-4 rounded-xl bg-soc-panel border border-soc-border space-y-1">
          <div className="text-xs font-mono text-slate-400">Primary Reasoning Engine</div>
          <div className="text-lg font-bold text-cyan-400 flex items-center space-x-1.5">
            <Cpu className="w-5 h-5" />
            <span>NVIDIA Nemotron</span>
          </div>
          <div className="text-[11px] font-mono text-slate-500 truncate">nemotron-3-ultra-550b</div>
        </div>

        <div className="p-4 rounded-xl bg-soc-panel border border-soc-border space-y-1">
          <div className="text-xs font-mono text-slate-400">Database Engine</div>
          <div className="text-lg font-bold text-slate-200 flex items-center space-x-1.5">
            <Database className="w-5 h-5 text-indigo-400" />
            <span>PostgreSQL / Async</span>
          </div>
          <div className="text-[11px] font-mono text-slate-500">SQLAlchemy 2.0 Async Session</div>
        </div>

        <div className="p-4 rounded-xl bg-soc-panel border border-soc-border space-y-1">
          <div className="text-xs font-mono text-slate-400">Execution Mode</div>
          <div className="text-lg font-bold text-amber-400 flex items-center space-x-1.5">
            <Lock className="w-5 h-5" />
            <span>DEMO_MODE Active</span>
          </div>
          <div className="text-[11px] font-mono text-slate-500">Deterministic & Offline Ready</div>
        </div>
      </div>

      {/* Synthetic Benchmark Configurations */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-xl font-bold text-white font-mono flex items-center space-x-2">
              <FileCode2 className="w-5 h-5 text-cyan-400" />
              <span>Synthetic Benchmark Datasets</span>
            </h2>
            <p className="text-xs text-slate-400">
              Verified synthetic benchmark configurations prepared for deterministic audits & learning loop evaluation.
            </p>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {samples.map((sample) => (
            <div
              key={sample.id}
              className="p-5 rounded-xl bg-soc-panel border border-soc-border hover:border-cyan-500/50 transition-all flex flex-col justify-between space-y-4 group"
            >
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-cyan-300 border border-slate-700 font-semibold">
                    {sample.vendor}
                  </span>
                  <span className="text-[10px] font-mono text-amber-400 bg-amber-950/60 px-2 py-0.5 rounded border border-amber-800/60">
                    SYNTHETIC BENCHMARK
                  </span>
                </div>
                <div>
                  <h3 className="text-base font-bold text-white group-hover:text-cyan-300 transition-colors">
                    {sample.device_type}
                  </h3>
                  <p className="text-xs text-slate-400 mt-1 leading-relaxed">
                    {sample.description}
                  </p>
                </div>
                <div className="space-y-1.5 pt-2 border-t border-slate-800">
                  <span className="text-[11px] font-mono text-slate-400">Evaluation Features:</span>
                  <div className="flex flex-wrap gap-1.5">
                    {sample.highlight_features.map((feat, idx) => (
                      <span
                        key={idx}
                        className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-900 text-slate-300 border border-slate-800"
                      >
                        {feat}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              <div className="pt-2 flex items-center justify-between text-xs font-mono text-slate-500">
                <span>{sample.filename}</span>
                <Link
                  href="/workflow"
                  className="text-cyan-400 hover:text-cyan-300 font-semibold flex items-center space-x-1"
                >
                  <span>Select & Audit</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Link>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
