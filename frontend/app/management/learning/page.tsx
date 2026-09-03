"use client";

import React, { useState, useEffect } from "react";
import {
  BrainCircuit,
  Sparkles,
  RefreshCw,
  CheckCircle2,
  GitBranch,
  BookOpen,
  Code,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchLearningRules } from "@/lib/api";
import { useRole } from "@/context/RoleContext";
import { useCopilot } from "@/components/copilot";

export default function AdaptiveLearningPage() {
  const { currentRole } = useRole();
  const { openCopilot } = useCopilot();
  const [rules, setRules] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  const loadRules = async () => {
    try {
      setLoading(true);
      const data = await fetchLearningRules(currentRole);
      setRules(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadRules();
  }, [currentRole]);

  return (
    <div className="space-y-6">
      <PageHeader
        title="Adaptive Vendor Learning Engine"
        description="Core implementation of the 'Teach Once. Audit Forever.' architecture. When SentinelX encounters an unknown vendor syntax or custom CLI variant, the Parser Agent learns the semantic AST mapping and persists it permanently across the enterprise."
        badge="Teach Once. Audit Forever."
        actions={
          <div className="flex items-center space-x-2">
            <button
              onClick={loadRules}
              className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
            <button
              onClick={() => openCopilot()}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-accent/50 text-mc-accent text-xs font-mono font-medium"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>Ask Copilot: "How was VendorX parsed?"</span>
            </button>
          </div>
        }
      />

      {/* ── Banner: Architectural USP ───────────────────────────────── */}
      <div className="p-5 rounded-md bg-mc-panel border border-mc-accent/40 shadow-lg flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-start space-x-3.5">
          <div className="p-2.5 rounded bg-mc-bg border border-mc-border text-mc-accent flex-shrink-0">
            <BrainCircuit className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-sm font-bold font-mono text-mc-text uppercase tracking-wide">
              Zero-Shot Grammar Generalization
            </h3>
            <p className="text-xs text-mc-muted font-sans mt-1 max-w-2xl">
              SentinelX normalizes heterogeneous syntax into a Canonical Unified AST. Once an operator verifies a syntax mapping for VendorX, all subsequent audits across Cisco, Juniper, Arista, and proprietary hardware evaluate without human intervention.
            </p>
          </div>
        </div>
        <div className="flex items-center space-x-2 font-mono text-xs text-mc-accent bg-mc-bg px-3 py-2 rounded border border-mc-border">
          <CheckCircle2 className="w-4 h-4 text-emerald-400" />
          <span>Continuous Learning Active</span>
        </div>
      </div>

      {/* ── Learned Syntax Mappings Table ───────────────────────────── */}
      <div className="rounded-md bg-mc-panel border border-mc-border shadow-md overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-mc-bg/70 text-mc-muted uppercase tracking-wider border-b border-mc-border">
              <tr>
                <th className="px-4 py-3">Vendor / Family</th>
                <th className="px-4 py-3">Source CLI Syntax</th>
                <th className="px-4 py-3">Canonical Unified AST Field</th>
                <th className="px-4 py-3">Confidence</th>
                <th className="px-4 py-3">Learned From</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-mc-border/40">
              {rules.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-4 py-12 text-center text-mc-muted">
                    {loading ? "Loading adaptive parser knowledge base..." : "No custom grammar mappings."}
                  </td>
                </tr>
              ) : (
                rules.map((rule) => (
                  <tr key={rule.id} className="hover:bg-mc-surface/50 transition-colors">
                    <td className="px-4 py-3">
                      <span className="font-bold text-mc-accent uppercase">{rule.vendor_id}</span>
                      <div className="text-[10px] text-mc-muted">{rule.rule_id}</div>
                    </td>
                    <td className="px-4 py-3">
                      <code className="p-1 rounded bg-mc-bg border border-mc-border text-red-400 text-[11px]">
                        {rule.raw_syntax}
                      </code>
                    </td>
                    <td className="px-4 py-3">
                      <code className="p-1 rounded bg-mc-bg border border-mc-border text-emerald-400 text-[11px]">
                        {rule.canonical_path}
                      </code>
                    </td>
                    <td className="px-4 py-3 font-bold text-mc-text">
                      {((rule.confidence || 0.98) * 100).toFixed(0)}%
                    </td>
                    <td className="px-4 py-3 text-mc-muted font-sans">
                      {rule.learned_from || "Audit audit-001 (VendorX Onboarding)"}
                    </td>
                    <td className="px-4 py-3">
                      <StatusBadge status={rule.status || "ACTIVE"} size="sm" />
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
