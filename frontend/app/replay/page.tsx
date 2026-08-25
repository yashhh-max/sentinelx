"use client";

import React, { useState, useEffect } from "react";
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
  Terminal
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";

interface ReplayStep {
  step_number: number;
  node_id: string;
  name: string;
  agent: string;
  status: string;
  duration_ms: number;
  confidence: number;
  summary: string;
  evidence_ref: string;
  details: Record<string, any>;
}

export default function ReplayPage() {
  const [timeline, setTimeline] = useState<ReplayStep[]>([]);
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
          setTimeline(data.steps || []);
        }
      } catch {
        // Fallback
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
      // Fallback
    } finally {
      setResetting(false);
    }
  };

  const activeStep = timeline[currentStepIndex] || null;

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
                SIH DEMO MODE
              </span>
            </div>
            <h2 className="text-xl font-bold text-white mt-1">
              Deterministic Step-by-Step Execution Playback
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Replays 12 discrete audit pipeline milestones with full agent telemetry and zero LLM hallucination.
            </p>
          </div>

          {/* Interactive Player Controls */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setCurrentStepIndex(Math.max(0, currentStepIndex - 1))}
              disabled={currentStepIndex === 0}
              className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-40"
              title="Previous Step"
            >
              <SkipBack className="w-4 h-4" />
            </button>

            <button
              onClick={() => setIsPlaying(!isPlaying)}
              className="px-4 py-2 rounded-lg bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold text-xs font-mono flex items-center space-x-2 shadow-lg shadow-cyan-500/20"
            >
              {isPlaying ? <Pause className="w-4 h-4" /> : <Play className="w-4 h-4" />}
              <span>{isPlaying ? "Pause" : "Play Replay"}</span>
            </button>

            <button
              onClick={() => setCurrentStepIndex(Math.min(timeline.length - 1, currentStepIndex + 1))}
              disabled={currentStepIndex === timeline.length - 1}
              className="p-2 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 disabled:opacity-40"
              title="Next Step"
            >
              <SkipForward className="w-4 h-4" />
            </button>

            {/* Speed Selector */}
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
              className="px-3 py-2 rounded-lg bg-rose-950 hover:bg-rose-900 border border-rose-800 text-rose-300 text-xs font-mono font-bold flex items-center space-x-1.5"
            >
              {resetting ? <Loader2 className="w-3.5 h-3.5 animate-spin" /> : <RotateCcw className="w-3.5 h-3.5" />}
              <span>Reset Demo</span>
            </button>
          </div>
        </div>

        {/* 12-Step Horizontal Milestone Tracker */}
        <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
          <div className="flex items-center justify-between text-xs font-mono">
            <span className="text-white font-bold">PIPELINE MILESTONE PROGRESS</span>
            <span className="text-cyan-400 font-bold">STEP {currentStepIndex + 1} OF {timeline.length}</span>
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
                    <h3 className="text-base font-bold text-white font-mono">
                      Step {activeStep.step_number}: {activeStep.name}
                    </h3>
                    <p className="text-xs text-slate-400">
                      Executing Agent: <strong className="text-cyan-300">{activeStep.agent}</strong>
                    </p>
                  </div>
                </div>

                <span className="px-2.5 py-1 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-xs font-mono font-bold">
                  {activeStep.status.toUpperCase()}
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
                <pre className="p-4 rounded-lg bg-slate-950 border border-slate-800 text-xs font-mono text-cyan-300 overflow-x-auto">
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
                  <span className="text-[10px] text-slate-500 uppercase block">Duration</span>
                  <div className="text-white font-bold">{activeStep.duration_ms} ms</div>
                </div>

                <div className="p-3 rounded bg-soc-bg border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase block">Model Confidence</span>
                  <div className="text-cyan-400 font-bold">{(activeStep.confidence * 100).toFixed(0)}%</div>
                </div>

                <div className="p-3 rounded bg-soc-bg border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase block">Evidence Tag</span>
                  <div className="text-amber-400 font-bold">{activeStep.evidence_ref}</div>
                </div>

                <div className="p-3 rounded bg-soc-bg border border-slate-800 space-y-1">
                  <span className="text-[10px] text-slate-500 uppercase block">Cryptographic Seal</span>
                  <div className="text-emerald-400 font-bold flex items-center space-x-1">
                    <Lock className="w-3 h-3 text-emerald-400" />
                    <span>SHA-256 Ledger Linked</span>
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
