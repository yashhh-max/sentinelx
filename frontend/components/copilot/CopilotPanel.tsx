"use client";

import React, { useState, useEffect, useRef } from "react";
import { useCopilot } from "./CopilotContext";
import { ChatMessage, MessageItem } from "./ChatMessage";
import { sendCopilotMessage, resetCopilotSession } from "@/lib/api";
import {
  Bot,
  X,
  Send,
  RotateCcw,
  Sparkles,
  Shield,
  Layers,
  Cpu,
  CornerDownLeft,
  ChevronRight,
  ShieldCheck,
  FileCheck,
  Flame,
  Wrench,
  BookOpen,
} from "lucide-react";

const QUICK_ACTIONS = [
  { label: "Analyze Current Audit", prompt: "Summarize AUD-DEMO-001 and highlight all non-compliant controls.", icon: Layers },
  { label: "Explain Current Finding", prompt: "Why was Router-17 marked non-compliant for SSH version?", icon: FileCheck },
  { label: "Show Critical Risks", prompt: "Which devices currently have the highest risk scores in the fleet?", icon: Flame },
  { label: "Check Audit Integrity", prompt: "Verify the cryptographic audit ledger integrity for AUD-DEMO-001.", icon: ShieldCheck },
  { label: "Show Remediation", prompt: "Show me the validated CLI remediation plan for finding FND-0017.", icon: Wrench },
  { label: "Explain Learning", prompt: "What proprietary syntax mappings did SentinelX learn recently?", icon: BookOpen },
  { label: "Generate Executive Summary", prompt: "Generate an executive compliance report for AUD-DEMO-001.", icon: Shield },
];

export function CopilotPanel() {
  const {
    isOpen,
    closeCopilot,
    activeContext,
    clearScopedContext,
    pendingPrompt,
    clearPendingPrompt,
    userRole,
    setUserRole,
    status,
  } = useCopilot();

  const [inputMessage, setInputMessage] = useState("");
  const [messages, setMessages] = useState<MessageItem[]>([
    {
      id: "welcome",
      role: "copilot",
      content:
        "**SentinelX AI Security Control Plane Initialized.**\n\n" +
        "I provide natural-language cybersecurity analysis grounded strictly in SentinelX deterministic audit records, evidence lines, and cryptographic ledgers.\n\n" +
        "Ask a question or select a Quick Action below.",
      timestamp: new Date().toISOString(),
      data: {
        confidence: "HIGH",
        provider_used: status?.nvidia_available ? "nvidia" : "local",
      },
    },
  ]);
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string | undefined>(undefined);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (pendingPrompt && isOpen) {
      handleSendMessage(pendingPrompt);
      clearPendingPrompt();
    }
  }, [pendingPrompt, isOpen]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  const handleSendMessage = async (textToSend?: string) => {
    const query = textToSend || inputMessage.trim();
    if (!query || loading) return;

    const userMsg: MessageItem = {
      id: `user-${Date.now()}`,
      role: "user",
      content: query,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMsg]);
    if (!textToSend) setInputMessage("");
    setLoading(true);

    try {
      const response = await sendCopilotMessage(
        query,
        activeContext || undefined,
        sessionId,
        userRole
      );

      setSessionId(response.session_id);

      const copilotMsg: MessageItem = {
        id: `copilot-${Date.now()}`,
        role: "copilot",
        content: response.answer,
        data: response,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, copilotMsg]);
    } catch (err: any) {
      const errorMsg: MessageItem = {
        id: `err-${Date.now()}`,
        role: "copilot",
        content: `**Error:** Unable to process Copilot query: ${err.message || err}`,
        data: { confidence: "INSUFFICIENT_EVIDENCE" },
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async () => {
    try {
      const res = await resetCopilotSession(sessionId);
      setSessionId(res.session_id);
      setMessages([
        {
          id: "welcome-reset",
          role: "copilot",
          content: "**Session Reset.** Ready for new inquiries.",
          timestamp: new Date().toISOString(),
          data: { confidence: "HIGH" },
        },
      ]);
    } catch (err) {
      console.error(err);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-sm transition-all duration-300">
      {/* Click outside to close */}
      <div className="flex-1" onClick={closeCopilot} />

      {/* Slide-over Control Panel */}
      <div className="w-full max-w-2xl h-full bg-mc-panel border-l border-mc-border shadow-2xl flex flex-col justify-between overflow-hidden animate-in slide-in-from-right duration-300">
        
        {/* ── HEADER ──────────────────────────────────────────────────────── */}
        <div className="p-4 border-b border-mc-border bg-mc-bg/80 flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-8 h-8 rounded-sm bg-mc-accent/10 border border-mc-accent/30 flex items-center justify-center text-mc-accent">
              <Bot className="w-4 h-4" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h2 className="font-display text-lg tracking-[0.1em] text-mc-text uppercase leading-none">
                  SENTINEL<span className="text-mc-accent">X</span> COPILOT
                </h2>
                <span className="flex items-center space-x-1 font-mono text-[9px] px-2 py-0.5 rounded-sm bg-mc-panel border border-mc-border text-mc-accent uppercase tracking-widest">
                  <span className="w-1.5 h-1.5 rounded-full bg-mc-pass-fg animate-pulse" />
                  <span>{status?.nvidia_available ? "NEMOTRON ONLINE" : "LOCAL FALLBACK"}</span>
                </span>
              </div>
              <p className="text-[10px] font-mono text-mc-muted uppercase tracking-wider mt-0.5">
                AI Cybersecurity Control Plane · SIH26155
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-2">
            {/* RBAC Role Selector */}
            <select
              value={userRole}
              onChange={(e) => setUserRole(e.target.value)}
              className="bg-mc-panel border border-mc-border text-mc-muted text-[10px] font-mono rounded-sm px-2 py-1 outline-none hover:border-mc-accent/40 transition-colors uppercase tracking-wider"
              title="Active SecOps Role"
            >
              <option value="SECURITY_ADMIN">Role: SECURITY_ADMIN</option>
              <option value="SOC_ANALYST">Role: SOC_ANALYST</option>
              <option value="CISO">Role: CISO</option>
              <option value="APPROVER">Role: APPROVER</option>
              <option value="AUDITOR">Role: AUDITOR</option>
            </select>

            <button
              onClick={handleReset}
              className="p-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
              title="Reset Conversation Session"
            >
              <RotateCcw className="w-3.5 h-3.5" />
            </button>

            <button
              onClick={closeCopilot}
              className="p-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
              title="Close Copilot"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          </div>
        </div>

        {/* ── SCOPED CONTEXT PILL (IF ACTIVE) ──────────────────────────────── */}
        {activeContext && (
          <div className="px-4 py-2 bg-mc-bg border-b border-mc-border flex items-center justify-between text-[11px] font-mono">
            <div className="flex items-center space-x-2">
              <span className="text-mc-muted uppercase tracking-wider">Scoped Target:</span>
              {activeContext.audit_id && (
                <span className="px-2 py-0.5 rounded-sm bg-mc-panel border border-mc-border text-mc-text">
                  AUD: {activeContext.audit_id}
                </span>
              )}
              {activeContext.finding_id && (
                <span className="px-2 py-0.5 rounded-sm bg-mc-panel border border-mc-border text-mc-accent">
                  FND: {activeContext.finding_id}
                </span>
              )}
              {activeContext.device_id && (
                <span className="px-2 py-0.5 rounded-sm bg-mc-panel border border-mc-border text-mc-text">
                  DEV: {activeContext.device_id}
                </span>
              )}
            </div>
            <button
              onClick={clearScopedContext}
              className="text-[10px] text-mc-muted hover:text-mc-fail-fg uppercase tracking-widest transition-colors"
            >
              Clear Scope
            </button>
          </div>
        )}

        {/* ── QUICK ACTIONS BAR ────────────────────────────────────────────── */}
        <div className="p-2.5 bg-mc-panel/50 border-b border-mc-border flex items-center space-x-1.5 overflow-x-auto no-scrollbar">
          <span className="text-[9px] font-mono text-mc-muted uppercase tracking-widest pl-1 shrink-0 flex items-center space-x-1">
            <Sparkles className="w-3 h-3 text-mc-accent" />
            <span>Quick:</span>
          </span>
          {QUICK_ACTIONS.map((qa, i) => (
            <button
              key={i}
              onClick={() => handleSendMessage(qa.prompt)}
              disabled={loading}
              className="shrink-0 text-[10px] font-mono px-2.5 py-1 rounded-sm bg-mc-bg hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text hover:border-mc-accent/40 transition-all flex items-center space-x-1.5 uppercase tracking-wider"
            >
              <qa.icon className="w-2.5 h-2.5 text-mc-accent" />
              <span>{qa.label}</span>
            </button>
          ))}
        </div>

        {/* ── MESSAGES LIST ────────────────────────────────────────────────── */}
        <div className="flex-1 p-4 overflow-y-auto space-y-4">
          {messages.map((msg) => (
            <ChatMessage key={msg.id} message={msg} />
          ))}

          {loading && (
            <div className="flex items-center space-x-3 p-3 rounded-md bg-mc-panel border border-mc-border font-mono text-xs text-mc-muted">
              <Bot className="w-4 h-4 text-mc-accent animate-spin" />
              <div className="space-y-1">
                <span className="text-mc-text font-semibold uppercase tracking-wider">
                  Analyzing Evidence & Querying SentinelX Engines...
                </span>
                <p className="text-[10px] text-mc-muted">
                  Invoking deterministic compliance tools and synthesizing grounded response via NVIDIA Nemotron.
                </p>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* ── INPUT BAR ────────────────────────────────────────────────────── */}
        <div className="p-4 border-t border-mc-border bg-mc-bg/90">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="flex items-center space-x-2"
          >
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Ask SentinelX Copilot (e.g., 'Why did Router-17 fail?', 'Verify audit integrity')..."
              disabled={loading}
              className="flex-1 bg-mc-panel border border-mc-border rounded-sm px-4 py-2.5 text-xs text-mc-text placeholder-mc-muted/60 font-mono outline-none focus:border-mc-accent/60 transition-colors"
            />
            <button
              type="submit"
              disabled={loading || !inputMessage.trim()}
              className="px-4 py-2.5 rounded-sm bg-mc-accent hover:bg-mc-accent2 disabled:opacity-40 text-mc-text text-xs font-mono font-semibold tracking-wider uppercase transition-colors flex items-center space-x-1.5 shadow-md"
            >
              <span>Ask</span>
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
          <div className="flex items-center justify-between text-[9px] font-mono text-mc-muted/60 mt-1.5 tracking-wider">
            <span>Press Enter to send · Grounded in live audit evidence</span>
            <span>Security Control Interface v1.0</span>
          </div>
        </div>

      </div>
    </div>
  );
}
