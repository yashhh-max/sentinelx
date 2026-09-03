"use client";

import React, { useState, useEffect } from "react";
import {
  CheckCircle2,
  XCircle,
  AlertTriangle,
  RefreshCw,
  Server,
  ShieldAlert,
  Clock,
  Code,
  FileDiff,
  Check,
  X,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchApprovals, decideApproval } from "@/lib/api";
import { useRole } from "@/context/RoleContext";

export default function ApprovalsGatePage() {
  const { currentRole, hasPermission } = useRole();
  const [approvals, setApprovals] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"PENDING" | "DECIDED">("PENDING");
  const [decisionNotes, setDecisionNotes] = useState<{ [id: string]: string }>({});
  const [actionInProgress, setActionInProgress] = useState<string | null>(null);

  const loadApprovals = async () => {
    try {
      setLoading(true);
      const data = await fetchApprovals(currentRole);
      setApprovals(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadApprovals();
  }, [currentRole]);

  const handleDecision = async (id: string, decision: "APPROVED" | "REJECTED") => {
    try {
      setActionInProgress(id);
      const notes = decisionNotes[id] || `Decided by ${currentRole} via Enterprise Management Gate`;
      await decideApproval(id, decision, notes, currentRole);
      loadApprovals();
    } catch (err: any) {
      alert(err.message || "Failed to record approval decision");
    } finally {
      setActionInProgress(null);
    }
  };

  const pendingApprovals = approvals.filter((a) => a.status === "PENDING");
  const decidedApprovals = approvals.filter((a) => a.status !== "PENDING");
  const displayedList = activeTab === "PENDING" ? pendingApprovals : decidedApprovals;

  return (
    <div className="space-y-6">
      <PageHeader
        title="Human-in-the-Loop Approvals Gate"
        description="Mandatory authorization gate for automated remediation scripts and router configuration pushes. High-risk actions require cryptographic human approval."
        badge="Zero-Trust Gate"
        actions={
          <button
            onClick={loadApprovals}
            className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>
        }
      />

      {/* ── Status Tabs ────────────────────────────────────────────── */}
      <div className="flex items-center space-x-2 border-b border-mc-border pb-1">
        <button
          onClick={() => setActiveTab("PENDING")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "PENDING"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <Clock className="w-4 h-4" />
          <span>Pending Decisions ({pendingApprovals.length})</span>
        </button>
        <button
          onClick={() => setActiveTab("DECIDED")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "DECIDED"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <CheckCircle2 className="w-4 h-4" />
          <span>Resolved History ({decidedApprovals.length})</span>
        </button>
      </div>

      {/* ── Approval Cards ─────────────────────────────────────────── */}
      <div className="space-y-4">
        {displayedList.length === 0 ? (
          <div className="p-12 text-center text-xs font-mono text-mc-muted rounded-md bg-mc-panel border border-mc-border">
            {loading ? "Loading approvals..." : "No requests found in this queue."}
          </div>
        ) : (
          displayedList.map((app) => (
            <div
              key={app.id}
              className="p-6 rounded-md bg-mc-panel border border-mc-border shadow-md space-y-4 font-mono text-xs"
            >
              {/* Header Row */}
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 pb-4 border-b border-mc-border/60">
                <div className="flex items-center space-x-3">
                  <div className="p-2 rounded bg-mc-bg border border-mc-border text-mc-accent">
                    <Server className="w-5 h-5" />
                  </div>
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="font-bold text-sm text-mc-text">{app.id}</span>
                      <StatusBadge status={app.status} size="sm" pulse={app.status === "PENDING"} />
                    </div>
                    <p className="text-[11px] text-mc-muted mt-0.5">
                      Target Device: <strong className="text-mc-text">{app.target_device || "Router-17"}</strong>
                    </p>
                  </div>
                </div>

                <div className="flex items-center space-x-3">
                  <div className="text-right">
                    <span className="text-[10px] text-mc-muted block">BLAST RADIUS</span>
                    <span className="font-semibold text-rose-400">{app.blast_radius || "Subnet: 10.0.1.0/24"}</span>
                  </div>
                  <div className="text-right pl-3 border-l border-mc-border/60">
                    <span className="text-[10px] text-mc-muted block">RISK SCORE</span>
                    <span className="font-bold text-amber-400 text-sm">{app.risk_score || "7.5"} / 10</span>
                  </div>
                </div>
              </div>

              {/* Justification & Commands Diff */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
                {/* Proposed Commands */}
                <div className="p-4 rounded bg-mc-bg border border-mc-border space-y-2">
                  <div className="flex items-center justify-between text-[11px] text-mc-muted">
                    <span className="flex items-center space-x-1.5 text-mc-text font-semibold">
                      <Code className="w-3.5 h-3.5 text-emerald-400" />
                      <span>Proposed Remediation Commands</span>
                    </span>
                    <span>CLI Push</span>
                  </div>
                  <pre className="p-3 rounded bg-mc-surface/70 text-emerald-400 text-[11px] font-mono overflow-x-auto whitespace-pre">
                    {Array.isArray(app.commands)
                      ? app.commands.join("\n")
                      : typeof app.commands === "string"
                      ? app.commands
                      : `configure terminal\nip ssh version 2\nline vty 0 4\n transport input ssh\nend\nwrite memory`}
                  </pre>
                </div>

                {/* Rollback Diff Preview */}
                <div className="p-4 rounded bg-mc-bg border border-mc-border space-y-2">
                  <div className="flex items-center justify-between text-[11px] text-mc-muted">
                    <span className="flex items-center space-x-1.5 text-mc-text font-semibold">
                      <FileDiff className="w-3.5 h-3.5 text-mc-accent" />
                      <span>Golden Baseline Diff</span>
                    </span>
                    <span>Config Mutation</span>
                  </div>
                  <pre className="p-3 rounded bg-mc-surface/70 text-mc-text text-[11px] font-mono overflow-x-auto whitespace-pre">
                    {`- ip ssh version 1\n+ ip ssh version 2\n  line vty 0 4\n- transport input telnet ssh\n+ transport input ssh`}
                  </pre>
                </div>
              </div>

              {/* Action Decision Area (Only when PENDING) */}
              {app.status === "PENDING" && (
                <div className="pt-4 border-t border-mc-border/60 flex flex-col md:flex-row md:items-center justify-between gap-4">
                  <div className="flex-1 max-w-md">
                    <input
                      type="text"
                      placeholder="Optional audit notes / authorization ticket (e.g. CHG-9482)..."
                      value={decisionNotes[app.id] || ""}
                      onChange={(e) =>
                        setDecisionNotes({ ...decisionNotes, [app.id]: e.target.value })
                      }
                      className="w-full px-3 py-1.5 rounded-sm bg-mc-bg border border-mc-border text-mc-text placeholder-mc-muted focus:outline-none focus:border-mc-accent"
                    />
                  </div>

                  {hasPermission("approvals.decide") ? (
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => handleDecision(app.id, "REJECTED")}
                        disabled={actionInProgress === app.id}
                        className="flex items-center space-x-1.5 px-4 py-1.5 rounded-sm bg-rose-500/10 text-rose-400 border border-rose-500/30 hover:bg-rose-500/20 font-semibold transition-colors"
                      >
                        <X className="w-3.5 h-3.5" />
                        <span>Reject Change</span>
                      </button>
                      <button
                        onClick={() => handleDecision(app.id, "APPROVED")}
                        disabled={actionInProgress === app.id}
                        className="flex items-center space-x-1.5 px-4 py-1.5 rounded-sm bg-emerald-500 hover:bg-emerald-600 text-white font-semibold transition-colors shadow-sm"
                      >
                        <Check className="w-3.5 h-3.5" />
                        <span>Authorize & Push</span>
                      </button>
                    </div>
                  ) : (
                    <div className="text-mc-muted text-[11px] flex items-center space-x-1.5">
                      <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
                      <span>Role "{currentRole}" does not have approval decision permission.</span>
                    </div>
                  )}
                </div>
              )}

              {/* Resolved notes */}
              {app.status !== "PENDING" && (
                <div className="pt-3 border-t border-mc-border/40 text-[11px] text-mc-muted flex items-center justify-between">
                  <span>Decided by: <strong className="text-mc-text">{app.decided_by || "Security Admin"}</strong></span>
                  <span>{app.decision_notes || "Authorized in change window"}</span>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
