"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { 
  PlaySquare, 
  Play, 
  Pause, 
  SkipBack, 
  SkipForward, 
  RotateCcw, 
  CheckCircle2, 
  ShieldCheck, 
  Cpu, 
  Layers, 
  Clock, 
  Sparkles, 
  FileText,
  Lock,
  Loader2,
  Terminal,
  GitFork,
  ArrowRight,
  Shield,
  GraduationCap,
  FileCheck2,
  FileInput
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";

interface ReplayStep {
  step_number: number;
  node_id: string;
  name: string;
  agent: string;
  category?: "input" | "analysis" | "security" | "learning" | "output";
  status: string;
  duration_ms: number;
  confidence: number;
  summary: string;
  evidence_ref: string;
  details: Record<string, any>;
}

// Canonical 12-Stage AUD-DEMO-001 Replay Timeline
const DEFAULT_REPLAY_STEPS: ReplayStep[] = [
  {
    step_number: 1,
    node_id: "ingestion",
    name: "Configuration Ingestion",
    agent: "IngestionAgent",
    category: "input",
    status: "completed",
    duration_ms: 12.0,
    confidence: 1.0,
    summary: "Ingested raw router config (1.4 KB), sanitized cleartext secrets, and calculated SHA-256 hash.",
    evidence_ref: "EV-INGEST-01",
    details: {
      filename: "edge-gw-01.cfg",
      filesize_bytes: 1420,
      sha256: "8f4e2b19284fa9c1e72b3f0d11a8c44e91d8e5b66c7f2a905f2c4a337e9b0c22",
      sanitized_tokens: ["enable password *REDACTED*", "snmp-server community *REDACTED*"],
    }
  },
  {
    step_number: 2,
    node_id: "vendor",
    name: "Vendor Identification Agent",
    agent: "VendorIdentificationAgent",
    category: "analysis",
    status: "completed",
    duration_ms: 2.8,
    confidence: 1.0,
    summary: "Identified Cisco IOS syntax dialect with 100% confidence.",
    evidence_ref: "EV-VENDOR-01",
    details: {
      detected_vendor: "Cisco",
      platform: "IOS-XE",
      matched_tokens: ["line vty", "ip ssh version", "hostname", "service password-encryption"],
    }
  },
  {
    step_number: 3,
    node_id: "parser",
    name: "Parser / AST Analysis",
    agent: "ConfigurationIntelligenceAgent",
    category: "analysis",
    status: "completed",
    duration_ms: 5.1,
    confidence: 1.0,
    summary: "Extracted 34 structured AST directives with 1-indexed source line evidence links.",
    evidence_ref: "EV-PARSE-01",
    details: {
      parsed_lines: 34,
      evidence_coverage: "97.1%",
      unknown_syntax_count: 0,
    }
  },
  {
    step_number: 4,
    node_id: "normalizer",
    name: "Normalization Agent",
    agent: "NormalizationAgent",
    category: "analysis",
    status: "completed",
    duration_ms: 2.0,
    confidence: 1.0,
    summary: "Mapped vendor syntax to normalized dotted-path security taxonomy (97.1% coverage).",
    evidence_ref: "EV-NORM-01",
    details: {
      mapped_fields: [
        "management.telnet.enabled",
        "management.ssh.version",
        "logging.syslog_enabled",
        "authentication.aaa_enabled",
        "services.unencrypted.http_server",
      ],
      coverage_pct: 97.1,
    }
  },
  {
    step_number: 5,
    node_id: "compliance",
    name: "Compliance Engine",
    agent: "ComplianceAgent",
    category: "security",
    status: "completed",
    duration_ms: 6.8,
    confidence: 1.0,
    summary: "Evaluated CIS Benchmark controls deterministically: 2 PASS, 4 FAIL (Score: 85.2%).",
    evidence_ref: "EV-COMPLIANCE-01",
    details: {
      score_pct: 85.2,
      findings_count: 4,
      failed_rules: ["CIS-TELNET-002", "CIS-SSH-001", "CIS-LOG-003", "CIS-AUTH-004"],
    }
  },
  {
    step_number: 6,
    node_id: "verifier",
    name: "Adversarial Verifier",
    agent: "AdversarialVerifierAgent",
    category: "security",
    status: "completed",
    duration_ms: 16.5,
    confidence: 0.92,
    summary: "Challenged findings: Confirmed Telnet vulnerability (no compensating ACL detected on line vty).",
    evidence_ref: "EV-VERIFY-01",
    details: {
      verdict: "CONFIRMED",
      compensating_controls_found: 0,
      false_positives_eliminated: 0,
    }
  },
  {
    step_number: 7,
    node_id: "unknown_pattern",
    name: "Unknown Pattern Detection",
    agent: "UnknownPatternAgent",
    category: "learning",
    status: "completed",
    duration_ms: 1.2,
    confidence: 1.0,
    summary: "Zero unmapped tokens detected in baseline configuration. Adaptive memory active.",
    evidence_ref: "EV-UNKNOWN-01",
    details: {
      unknown_patterns_detected: 0,
      adaptive_memory_status: "READY",
    }
  },
  {
    step_number: 8,
    node_id: "hitl_teaching",
    name: "Human-in-the-Loop / Teach Once",
    agent: "TrainingAgent",
    category: "learning",
    status: "completed",
    duration_ms: 0.0,
    confidence: 1.0,
    summary: "SecOps administrator policy approved for continuous learning memory reuse.",
    evidence_ref: "EV-HITL-01",
    details: {
      secops_gate: "PASSED",
      mode: "TEACH_ONCE",
    }
  },
  {
    step_number: 9,
    node_id: "memory_update",
    name: "Training Memory Update",
    agent: "KnowledgeMemoryAgent",
    category: "learning",
    status: "completed",
    duration_ms: 3.1,
    confidence: 1.0,
    summary: "Persisted compiled regex grammar rules to sqlite knowledge base for 100% future recognition.",
    evidence_ref: "EV-MEMORY-01",
    details: {
      resolution_rate: "100.0%",
      patterns_indexed: 32,
    }
  },
  {
    step_number: 10,
    node_id: "remediation",
    name: "Remediation Agent",
    agent: "RemediationAgent",
    category: "output",
    status: "completed",
    duration_ms: 8.1,
    confidence: 1.0,
    summary: "Generated zero-risk reversible CLI playbooks with automated rollback runbooks.",
    evidence_ref: "EV-REMED-01",
    details: {
      playbook_commands: ["line vty 0 4", "transport input ssh", "no ip http server"],
      rollback_commands: ["line vty 0 4", "transport input telnet ssh", "ip http server"],
      ast_dry_run_validation: "100% COMPLIANT",
    }
  },
  {
    step_number: 11,
    node_id: "reporting",
    name: "Reporting Agent",
    agent: "ReportingAgent",
    category: "output",
    status: "completed",
    duration_ms: 7.0,
    confidence: 1.0,
    summary: "Generated CISO Executive PDF, Technical Report, and CSV Compliance Matrix.",
    evidence_ref: "EV-REPORT-01",
    details: {
      deliverables: ["Executive PDF", "Technical Markdown", "CSV Matrix", "Canonical JSON"],
    }
  },
  {
    step_number: 12,
    node_id: "audit_trail",
    name: "SHA-256 Audit Trail / Final Report",
    agent: "AuditTrailAgent",
    category: "output",
    status: "completed",
    duration_ms: 4.5,
    confidence: 1.0,
    summary: "Sealed 8-block cryptographic SHA-256 ledger with immutable Merkle root proof.",
    evidence_ref: "EV-LEDGER-01",
    details: {
      ledger_block_count: 8,
      merkle_root: "c4ca4238a0b923820dcc509a6f75849b297384a51e60f06a6b1076f7c87c1264",
      chain_integrity: "VERIFIED",
    }
  },
];

export default function ReplayPage() {
  const [timeline, setTimeline] = useState<ReplayStep[]>(DEFAULT_REPLAY_STEPS);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [playbackSpeed, setPlaybackSpeed] = useState<number>(1);
  const [auditId, setAuditId] = useState("AUD-DEMO-001");
  const [resetting, setResetting] = useState(false);

  useEffect(() => {
    const fetchReplay = async () => {
      try {
        const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/audits/${auditId}/replay`);
        if (res.ok) {
          const data = await res.json();
          if (data && data.steps && data.steps.length > 0) {
            setTimeline(data.steps);
          }
        }
      } catch {
        // Retain standard default replay steps
      }
    };
    fetchReplay();
  }, [auditId]);

  useEffect(() => {
    let interval: any = null;
    if (isPlaying) {
      interval = setInterval(() => {
        setCurrentStepIndex((prev) => {
          if (prev < timeline.length - 1) {
            return prev + 1;
          } else {
            setIsPlaying(false);
            return prev;
          }
        });
      }, 2000 / playbackSpeed);
    }
    return () => clearInterval(interval);
  }, [isPlaying, playbackSpeed, timeline.length]);

  const handleResetDemo = async () => {
    setResetting(true);
    try {
      await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/audits/${auditId}/reset-demo`, {
        method: "POST",
      });
      setCurrentStepIndex(0);
      setIsPlaying(false);
    } catch {
      setCurrentStepIndex(0);
      setIsPlaying(false);
    } finally {
      setResetting(false);
    }
  };

  const handleRestart = () => {
    setCurrentStepIndex(0);
    setIsPlaying(true);
  };

  const activeStep = timeline[currentStepIndex] || timeline[0];

  return (
    <div className="min-h-screen bg-soc-bg text-slate-100 flex flex-col font-sans">
      <Navbar />

      <main className="flex-1 max-w-7xl mx-auto w-full p-6 space-y-6">
        {/* Top Header & Replay Controls */}
        <div className="bg-soc-panel border border-soc-border rounded-xl p-6 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <PlaySquare className="w-5 h-5 text-amber-400" />
              <span className="text-xs font-mono font-bold text-white uppercase tracking-wider">
                End-to-End Multi-Agent Audit Replay Player
              </span>
              <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-400 border border-amber-800 text-[10px] font-mono">
                AUD-DEMO-001
              </span>
            </div>
            <h2 className="text-xl font-bold text-white mt-1">
              Deterministic Step-by-Step Execution Playback
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Replays the full 12-stage SentinelX audit pipeline with real telemetry, source evidence links, and SHA-256 seal.
            </p>
          </div>

          {/* Interactive Player Controls */}
          <div className="flex flex-wrap items-center gap-2">
            {/* Restart Button */}
            <button
              onClick={handleRestart}
              className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 transition-colors"
              title="Restart from Step 1"
            >
              <RotateCcw className="w-4 h-4" />
            </button>

            {/* Previous Step Button */}
            <button
              onClick={() => setCurrentStepIndex(Math.max(0, currentStepIndex - 1))}
              disabled={currentStepIndex === 0}
              className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-40 transition-colors"
              title="Previous Step"
            >
              <SkipBack className="w-4 h-4" />
            </button>

            {/* Play / Pause Button */}
            <button
              onClick={() => setIsPlaying(!isPlaying)}
              className="px-4 py-2 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold text-xs font-mono flex items-center space-x-2 shadow-lg shadow-cyan-500/20 transition-all"
            >
              {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
              <span>{isPlaying ? "Pause" : "Play Replay"}</span>
            </button>

            {/* Next Step Button */}
            <button
              onClick={() => setCurrentStepIndex(Math.min(timeline.length - 1, currentStepIndex + 1))}
              disabled={currentStepIndex === timeline.length - 1}
              className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-40 transition-colors"
              title="Next Step"
            >
              <SkipForward className="w-4 h-4" />
            </button>

            {/* Playback Speed Selector */}
            <div className="flex items-center bg-slate-900 border border-slate-700 rounded-lg p-0.5 text-xs font-mono">
              {[0.5, 1, 2].map((spd) => (
                <button
                  key={spd}
                  onClick={() => setPlaybackSpeed(spd)}
                  className={`px-2 py-1 rounded ${playbackSpeed === spd ? "bg-cyan-500 text-slate-950 font-bold" : "text-slate-400 hover:text-white"}`}
                >
                  {spd}x
                </button>
              ))}
            </div>

            {/* Reset Demo Button */}
            <button
              onClick={handleResetDemo}
              disabled={resetting}
              className="px-3 py-2 rounded-lg bg-rose-950 hover:bg-rose-900 border border-rose-800 text-rose-300 text-xs font-mono font-bold flex items-center space-x-1.5 transition-colors"
              title="Reset Demo to Initial Baseline"
            >
              {resetting ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <RotateCcw className="w-3.5 h-3.5" />}
              <span>Reset Demo</span>
            </button>

            {/* Workflow Canvas Link */}
            <Link
              href="/workflow"
              className="px-3 py-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-cyan-800 text-cyan-300 text-xs font-mono font-bold flex items-center space-x-1.5 transition-colors"
            >
              <GitFork className="w-3.5 h-3.5 text-cyan-400" />
              <span>Workflow View</span>
            </Link>
          </div>
        </div>

        {/* 12-Step Horizontal Milestone Tracker */}
        <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
          <div className="flex items-center justify-between text-xs font-mono">
            <span className="text-white font-bold flex items-center space-x-2">
              <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse"></span>
              <span>12-STAGE PIPELINE MILESTONES</span>
            </span>
            <span className="text-cyan-400 font-bold">STEP {currentStepIndex + 1} OF {timeline.length}</span>
          </div>

          {/* Progress Bar */}
          <div className="w-full bg-slate-900 rounded-full h-1.5 overflow-hidden">
            <div
              className="bg-cyan-400 h-full transition-all duration-300"
              style={{ width: `${((currentStepIndex + 1) / timeline.length) * 100}%` }}
            ></div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-12 gap-1.5 text-[10px] font-mono">
            {timeline.map((st, idx) => {
              const isPast = idx < currentStepIndex;
              const isCurrent = idx === currentStepIndex;
              return (
                <button
                  key={st.step_number}
                  onClick={() => {
                    setCurrentStepIndex(idx);
                    setIsPlaying(false);
                  }}
                  className={`p-2 rounded-lg text-left transition-all border ${
                    isCurrent
                      ? "bg-cyan-950 border-cyan-400 text-cyan-300 shadow-md shadow-cyan-500/20 font-bold ring-1 ring-cyan-400"
                      : isPast
                      ? "bg-slate-900/90 border-emerald-800 text-emerald-400"
                      : "bg-slate-900/40 border-slate-800 text-slate-500"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span>#{st.step_number}</span>
                    {isPast ? <CheckCircle2 className="w-2.5 h-2.5 text-emerald-400" /> : null}
                  </div>
                  <div className="truncate font-sans font-semibold mt-0.5">{st.name}</div>
                </button>
              );
            })}
          </div>
        </div>

        {/* Active Node Detail Inspection Grid */}
        {activeStep && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left Column: Step & Agent Summary */}
            <div className="lg:col-span-2 bg-soc-panel border border-soc-border rounded-xl p-6 shadow-xl space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div className="flex items-center space-x-3">
                  <div className="w-9 h-9 rounded-lg bg-cyan-950 border border-cyan-500/40 flex items-center justify-center text-cyan-400">
                    <Cpu className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-base font-bold text-white font-mono flex items-center space-x-2">
                      <span>Step {activeStep.step_number}: {activeStep.name}</span>
                    </h3>
                    <p className="text-xs text-slate-400">
                      Executing Agent: <strong className="text-cyan-300">{activeStep.agent}</strong>
                    </p>
                  </div>
                </div>

                <span className="px-2.5 py-1 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-xs font-mono font-bold uppercase">
                  {activeStep.status}
                </span>
              </div>

              {/* Summary Description */}
              <div className="p-4 rounded-lg bg-soc-bg border border-slate-800 space-y-2">
                <span className="text-[10px] font-mono text-slate-400 uppercase tracking-wider block">Decision & Verdict</span>
                <p className="text-xs text-slate-200 leading-relaxed font-sans">{activeStep.summary}</p>
              </div>

              {/* Technical Structured Payload */}
              <div className="space-y-2">
                <span className="text-[10px] font-mono text-slate-400 uppercase tracking-wider block">Structured Node Payload Details</span>
                <pre className="p-4 rounded-lg bg-slate-950 border border-slate-800 text-xs font-mono text-cyan-300 overflow-x-auto max-h-72">
                  {JSON.stringify(activeStep.details, null, 2)}
                </pre>
              </div>
            </div>

            {/* Right Column: Execution Telemetry & Evidence */}
            <div className="bg-soc-panel border border-soc-border rounded-xl p-6 shadow-xl space-y-4">
              <h4 className="text-xs font-bold text-white font-mono uppercase tracking-wider border-b border-slate-800 pb-3">
                Execution Telemetry & Governance
              </h4>

              <div className="space-y-3 font-mono text-xs">
                <div className="p-3 rounded bg-soc-bg border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase block">Execution Duration</span>
                  <div className="text-white font-bold">{activeStep.duration_ms} ms</div>
                </div>

                <div className="p-3 rounded bg-soc-bg border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase block">Confidence Score</span>
                  <div className="text-cyan-400 font-bold">{(activeStep.confidence * 100).toFixed(0)}%</div>
                </div>

                <div className="p-3 rounded bg-soc-bg border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase block">Evidence Tag Reference</span>
                  <div className="text-amber-400 font-bold">{activeStep.evidence_ref}</div>
                </div>

                <div className="p-3 rounded bg-soc-bg border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase block">Cryptographic Seal</span>
                  <div className="text-emerald-400 font-bold flex items-center space-x-1">
                    <Lock className="w-3 h-3 text-emerald-400" />
                    <span>SHA-256 Immutable Ledger</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
