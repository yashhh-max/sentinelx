"use client";

import React from "react";
import { CopilotChatResponse } from "@/lib/api";
import { ToolExecutionTrace } from "./ToolExecution";
import { EvidenceCitationCard } from "./EvidenceCitation";
import { CopilotActionCard } from "./ActionCard";
import { Bot, User, ShieldCheck, Cpu, Zap, Activity, CheckCircle2 } from "lucide-react";

export interface MessageItem {
  id: string;
  role: "user" | "copilot" | "system";
  content: string;
  data?: Partial<CopilotChatResponse>;
  timestamp: string;
}

export function ChatMessage({ message }: { message: MessageItem }) {
  const isUser = message.role === "user";
  const isFastPath = message.data?.execution_mode === "FAST_FACTUAL";
  const summary = message.data?.finding_summary;
  const telemetry = message.data?.telemetry;

  return (
    <div className={`flex flex-col space-y-2 ${isUser ? "items-end" : "items-start"}`}>
      {/* Header bar */}
      <div className="flex items-center space-x-2 text-[10px] font-mono text-mc-muted uppercase tracking-wider px-1">
        {isUser ? (
          <>
            <span>SecOps Admin</span>
            <User className="w-3 h-3 text-mc-accent" />
          </>
        ) : (
          <>
            <Bot className="w-3.5 h-3.5 text-mc-accent" />
            <span className="text-mc-text font-semibold">SentinelX Copilot</span>

            {/* Execution Path Badge */}
            {isFastPath ? (
              <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-pass-bg/40 border border-mc-pass-fg/30 text-mc-pass-fg font-mono">
                <Zap className="w-2.5 h-2.5" />
                <span>FAST FACTUAL</span>
              </span>
            ) : (
              <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-accent/10 border border-mc-accent/30 text-mc-accent font-mono">
                <Cpu className="w-2.5 h-2.5" />
                <span>NEMOTRON REASONING</span>
              </span>
            )}

            {message.data?.confidence && (
              <span
                className={`text-[9px] px-1.5 py-0.5 rounded-sm font-bold uppercase tracking-widest ${
                  message.data.confidence === "HIGH"
                    ? "bg-mc-pass-bg text-mc-pass-fg border border-mc-pass-fg/30"
                    : message.data.confidence === "MEDIUM"
                    ? "bg-mc-warn-bg text-mc-warn-fg border border-mc-warn-fg/30"
                    : "bg-mc-fail-bg text-mc-fail-fg border border-mc-fail-fg/30"
                }`}
              >
                {message.data.confidence} CONFIDENCE
              </span>
            )}
          </>
        )}
      </div>

      {/* Message Body */}
      <div
        className={`max-w-[90%] rounded-md p-4 text-sm leading-relaxed ${
          isUser
            ? "bg-mc-panel border border-mc-border text-mc-text font-body"
            : "bg-mc-panel/90 border border-mc-border/80 text-mc-text/95 font-body shadow-lg"
        }`}
      >
        {/* Precomputed Finding Summary Stamp Card (if present) */}
        {summary && (
          <div className="mb-3 p-3 rounded bg-mc-bg border border-mc-border/90 space-y-2">
            <div className="flex items-center justify-between border-b border-mc-border/50 pb-1.5">
              <span className="text-[10px] font-mono font-bold text-mc-accent uppercase tracking-wider">
                [ FINDING SUMMARY STAMP ]
              </span>
              <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-mc-fail-bg text-mc-fail-fg border border-mc-fail-fg/30 font-bold">
                {summary.risk} RISK
              </span>
            </div>
            <div className="grid grid-cols-2 gap-2 text-[11px] font-mono">
              <div>
                <span className="text-mc-muted block text-[10px]">DEVICE & CONTROL</span>
                <span className="text-mc-text font-semibold">{summary.device} / {summary.control_id}</span>
              </div>
              <div>
                <span className="text-mc-muted block text-[10px]">VERIFIER STATUS</span>
                <span className="text-mc-pass-fg font-semibold flex items-center space-x-1">
                  <CheckCircle2 className="w-3 h-3 inline" />
                  <span>{summary.verification_status}</span>
                </span>
              </div>
              <div>
                <span className="text-mc-muted block text-[10px]">DETECTED STATE</span>
                <span className="text-mc-fail-fg font-medium">{summary.actual}</span>
              </div>
              <div>
                <span className="text-mc-muted block text-[10px]">REQUIRED STATE</span>
                <span className="text-mc-pass-fg font-medium">{summary.expected}</span>
              </div>
            </div>
            {summary.evidence_ref && (
              <div className="text-[10px] font-mono text-mc-muted pt-1 border-t border-mc-border/40">
                <span>AUTHORITATIVE EVIDENCE: </span>
                <span className="text-mc-text">{summary.evidence_ref}</span>
              </div>
            )}
          </div>
        )}

        {/* Render formatted message text */}
        <div className="space-y-3 whitespace-pre-wrap text-xs font-body">
          {message.content.split("\n\n").map((para, i) => {
            if (para.startsWith("```")) {
              const codeLines = para.replace(/```[a-z]*/g, "").trim();
              return (
                <pre key={i} className="p-3 rounded-sm bg-mc-bg border border-mc-border font-mono text-[11px] text-mc-text overflow-x-auto">
                  <code>{codeLines}</code>
                </pre>
              );
            }
            return (
              <p key={i} className="leading-relaxed">
                {para.split("**").map((chunk, j) => (j % 2 === 1 ? <strong key={j} className="text-mc-text font-semibold">{chunk}</strong> : chunk))}
              </p>
            );
          })}
        </div>

        {/* Latency & Telemetry Micro-Pill */}
        {telemetry && (
          <div className="mt-3 pt-2 border-t border-mc-border/40 flex items-center space-x-3 text-[9px] font-mono text-mc-muted">
            <span className="flex items-center space-x-1">
              <Activity className="w-2.5 h-2.5 text-mc-accent" />
              <span>TOTAL: {telemetry.total_latency_ms}ms</span>
            </span>
            <span>INTENT: {telemetry.intent_classification_ms}ms</span>
            <span>RETRIEVAL: {telemetry.retrieval_ms}ms</span>
            {telemetry.llm_ms > 0 && <span>LLM: {telemetry.llm_ms}ms</span>}
            <span>GUARD: {telemetry.guard_ms}ms</span>
            {telemetry.cache_hit && (
              <span className="text-mc-pass-fg font-bold">⚡ CACHE HIT</span>
            )}
          </div>
        )}

        {/* Tool Activity Trace */}
        {message.data?.tools_used && message.data.tools_used.length > 0 && (
          <ToolExecutionTrace tools={message.data.tools_used} />
        )}

        {/* Evidence Citations */}
        {message.data?.citations && message.data.citations.length > 0 && (
          <div className="mt-3 pt-2 border-t border-mc-border space-y-2">
            <span className="text-[10px] font-mono tracking-widest text-mc-muted uppercase block">
              Evidence Citations ({message.data.citations.length})
            </span>
            <div className="space-y-1.5">
              {message.data.citations.map((c, idx) => (
                <EvidenceCitationCard key={idx} citation={c} />
              ))}
            </div>
          </div>
        )}

        {/* Available Action Buttons */}
        {message.data?.actions && message.data.actions.length > 0 && (
          <div className="mt-3 pt-2 border-t border-mc-border flex flex-wrap gap-2">
            {message.data.actions.map((act, idx) => (
              <CopilotActionCard key={idx} action={act} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
