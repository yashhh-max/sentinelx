"use client";

import React, { useState, useEffect } from "react";
import {
  ShieldAlert,
  Plus,
  Filter,
  CheckCircle2,
  XCircle,
  Clock,
  RefreshCw,
  AlertTriangle,
  User,
  Shield,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchExceptions, createException, reviewException } from "@/lib/api";
import { useRole } from "@/context/RoleContext";

export default function ExceptionsPage() {
  const { currentRole, hasPermission } = useRole();
  const [exceptions, setExceptions] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [selectedException, setSelectedException] = useState<any>(null);

  // Request Modal
  const [showRequestModal, setShowRequestModal] = useState(false);
  const [findingId, setFindingId] = useState("fnd-demo-router17-ssh");
  const [deviceName, setDeviceName] = useState("Router-17");
  const [controlId, setControlId] = useState("CIS-SSH-001");
  const [reason, setReason] = useState("Legacy client gateway requires temporary SSHv1 negotiation");
  const [justification, setJustification] = useState("Critical legacy SCADA monitoring terminal migration scheduled for Q4.");
  const [compensatingControl, setCompensatingControl] = useState("Restricted management subnet ACL 10.0.99.0/24 and continuous port mirror audit.");
  const [residualRisk, setResidualRisk] = useState("MEDIUM");
  const [durationDays, setDurationDays] = useState(60);

  const loadExceptions = async () => {
    try {
      setLoading(true);
      const data = await fetchExceptions(currentRole, statusFilter === "ALL" ? undefined : statusFilter);
      setExceptions(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadExceptions();
  }, [currentRole, statusFilter]);

  const handleCreateException = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await createException(
        {
          finding_id: findingId,
          device_name: deviceName,
          control_id: controlId,
          reason,
          business_justification: justification,
          compensating_control: compensatingControl,
          residual_risk: residualRisk,
          duration_days: Number(durationDays),
        },
        currentRole
      );
      setShowRequestModal(false);
      loadExceptions();
    } catch (err: any) {
      alert(err.message || "Failed to submit exception request");
    }
  };

  const handleReview = async (id: string, decision: "APPROVED" | "REJECTED") => {
    try {
      await reviewException(id, decision, `Reviewed via Management Portal as ${currentRole}`, currentRole);
      setSelectedException(null);
      loadExceptions();
    } catch (err: any) {
      alert(err.message || "Failed to review exception");
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Compliance Exceptions & Risk Waivers"
        description="Formal risk acceptance governance with compensating controls verification, time-bound expirations, and dual-approval workflows."
        badge="Governance & Risk"
        actions={
          <div className="flex items-center space-x-2">
            <button
              onClick={loadExceptions}
              className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
            {hasPermission("exceptions.request") && (
              <button
                onClick={() => setShowRequestModal(true)}
                className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-accent hover:bg-mc-accent-bright text-white text-xs font-mono font-semibold transition-all shadow-sm"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Request Exception</span>
              </button>
            )}
          </div>
        }
      />

      {/* ── Filter Bar ─────────────────────────────────────────────── */}
      <div className="p-4 rounded-md bg-mc-panel border border-mc-border flex items-center justify-between">
        <div className="flex items-center space-x-2 text-xs font-mono text-mc-muted">
          <Filter className="w-3.5 h-3.5" />
          <span>Status Filter:</span>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2 py-1 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
          >
            <option value="ALL">All Statuses</option>
            <option value="PENDING">Pending Review</option>
            <option value="APPROVED">Approved Active</option>
            <option value="REJECTED">Rejected</option>
            <option value="EXPIRED">Expired</option>
          </select>
        </div>
        <span className="text-xs font-mono text-mc-muted">{exceptions.length} exceptions recorded</span>
      </div>

      {/* ── Table ──────────────────────────────────────────────────── */}
      <div className="rounded-md bg-mc-panel border border-mc-border shadow-md overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-mc-bg/70 text-mc-muted uppercase tracking-wider border-b border-mc-border">
              <tr>
                <th className="px-4 py-3">ID / Device</th>
                <th className="px-4 py-3">Control / Framework</th>
                <th className="px-4 py-3">Reason & Justification</th>
                <th className="px-4 py-3">Compensating Control</th>
                <th className="px-4 py-3">Risk Level</th>
                <th className="px-4 py-3">Requested By</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-mc-border/40">
              {exceptions.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-12 text-center text-mc-muted">
                    {loading ? "Loading compliance exceptions..." : "No exceptions match current filter."}
                  </td>
                </tr>
              ) : (
                exceptions.map((exc) => (
                  <tr
                    key={exc.id}
                    className="hover:bg-mc-surface/50 transition-colors cursor-pointer"
                    onClick={() => setSelectedException(exc)}
                  >
                    <td className="px-4 py-3">
                      <div className="font-bold text-mc-accent">{exc.id}</div>
                      <div className="text-[10px] text-mc-muted">{exc.device_name}</div>
                    </td>
                    <td className="px-4 py-3 font-semibold text-mc-text">{exc.control_id}</td>
                    <td className="px-4 py-3 max-w-xs">
                      <div className="truncate text-mc-text">{exc.reason}</div>
                      <div className="text-[10px] text-mc-muted truncate">{exc.business_justification}</div>
                    </td>
                    <td className="px-4 py-3 max-w-xs text-mc-muted truncate">
                      {exc.compensating_control}
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={`px-1.5 py-0.5 rounded text-[10px] border ${
                          exc.residual_risk === "HIGH"
                            ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                            : "bg-amber-500/10 text-amber-400 border-amber-500/30"
                        }`}
                      >
                        {exc.residual_risk}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-mc-muted truncate">{exc.requested_by}</td>
                    <td className="px-4 py-3">
                      <StatusBadge status={exc.status} size="sm" />
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedException(exc);
                        }}
                        className="px-2.5 py-1 rounded bg-mc-bg border border-mc-border hover:border-mc-accent text-mc-muted hover:text-mc-accent text-[11px] transition-colors"
                      >
                        Details
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* ── Review Dialog Modal ────────────────────────────────────── */}
      {selectedException && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div className="w-full max-w-xl rounded-lg bg-mc-panel border border-mc-border shadow-2xl p-6 space-y-4 font-mono text-xs">
            <div className="flex items-center justify-between border-b border-mc-border pb-3">
              <div className="flex items-center space-x-2">
                <ShieldAlert className="w-4 h-4 text-mc-accent" />
                <span className="font-bold text-sm text-mc-text uppercase">Exception Details: {selectedException.id}</span>
              </div>
              <button onClick={() => setSelectedException(null)} className="text-mc-muted hover:text-mc-text">
                ✕
              </button>
            </div>

            <div className="space-y-3">
              <div className="grid grid-cols-2 gap-3 p-3 rounded bg-mc-bg border border-mc-border">
                <div>
                  <span className="text-[10px] text-mc-muted">TARGET DEVICE</span>
                  <div className="font-semibold text-mc-text">{selectedException.device_name}</div>
                </div>
                <div>
                  <span className="text-[10px] text-mc-muted">CONTROL ID</span>
                  <div className="font-semibold text-mc-text">{selectedException.control_id}</div>
                </div>
              </div>

              <div>
                <span className="text-[10px] text-mc-muted">TECHNICAL REASON</span>
                <p className="text-mc-text font-sans text-xs mt-0.5">{selectedException.reason}</p>
              </div>

              <div>
                <span className="text-[10px] text-mc-muted">BUSINESS JUSTIFICATION</span>
                <p className="text-mc-text font-sans text-xs mt-0.5">{selectedException.business_justification}</p>
              </div>

              <div>
                <span className="text-[10px] text-mc-muted">COMPENSATING CONTROLS</span>
                <p className="text-emerald-400 font-sans text-xs mt-0.5">{selectedException.compensating_control}</p>
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-mc-border/60">
                <span className="text-mc-muted">Current Status:</span>
                <StatusBadge status={selectedException.status} size="sm" />
              </div>
            </div>

            {/* Approval Controls */}
            <div className="flex items-center justify-between pt-3 border-t border-mc-border">
              <button
                onClick={() => setSelectedException(null)}
                className="px-3 py-1.5 rounded bg-mc-surface text-mc-muted hover:text-mc-text"
              >
                Close
              </button>

              {hasPermission("exceptions.approve") && selectedException.status === "PENDING" && (
                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => handleReview(selectedException.id, "REJECTED")}
                    className="flex items-center space-x-1 px-3 py-1.5 rounded bg-rose-500/20 text-rose-400 border border-rose-500/40 hover:bg-rose-500/30"
                  >
                    <XCircle className="w-3.5 h-3.5" />
                    <span>Reject</span>
                  </button>
                  <button
                    onClick={() => handleReview(selectedException.id, "APPROVED")}
                    className="flex items-center space-x-1 px-3.5 py-1.5 rounded bg-emerald-500 hover:bg-emerald-600 text-white font-semibold shadow-sm"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    <span>Approve Risk Waiver</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ── Request Exception Modal ─────────────────────────────────── */}
      {showRequestModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div className="w-full max-w-lg rounded-lg bg-mc-panel border border-mc-border shadow-2xl p-6 space-y-4 font-mono text-xs">
            <div className="flex items-center justify-between border-b border-mc-border pb-3">
              <span className="font-bold text-sm text-mc-text uppercase">Request Compliance Exception</span>
              <button onClick={() => setShowRequestModal(false)} className="text-mc-muted hover:text-mc-text">
                ✕
              </button>
            </div>

            <form onSubmit={handleCreateException} className="space-y-3">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">TARGET DEVICE</label>
                  <input
                    type="text"
                    required
                    value={deviceName}
                    onChange={(e) => setDeviceName(e.target.value)}
                    className="w-full px-2 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  />
                </div>
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">CONTROL ID</label>
                  <input
                    type="text"
                    required
                    value={controlId}
                    onChange={(e) => setControlId(e.target.value)}
                    className="w-full px-2 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  />
                </div>
              </div>

              <div>
                <label className="block text-mc-muted text-[10px] mb-1">REASON FOR EXCEPTION</label>
                <textarea
                  rows={2}
                  required
                  value={reason}
                  onChange={(e) => setReason(e.target.value)}
                  className="w-full p-2 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>

              <div>
                <label className="block text-mc-muted text-[10px] mb-1">BUSINESS JUSTIFICATION</label>
                <textarea
                  rows={2}
                  required
                  value={justification}
                  onChange={(e) => setJustification(e.target.value)}
                  className="w-full p-2 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>

              <div>
                <label className="block text-mc-muted text-[10px] mb-1">COMPENSATING CONTROLS</label>
                <textarea
                  rows={2}
                  required
                  value={compensatingControl}
                  onChange={(e) => setCompensatingControl(e.target.value)}
                  className="w-full p-2 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">RESIDUAL RISK</label>
                  <select
                    value={residualRisk}
                    onChange={(e) => setResidualRisk(e.target.value)}
                    className="w-full px-2 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  >
                    <option value="LOW">LOW</option>
                    <option value="MEDIUM">MEDIUM</option>
                    <option value="HIGH">HIGH</option>
                  </select>
                </div>
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">DURATION (DAYS)</label>
                  <input
                    type="number"
                    min={1}
                    max={365}
                    value={durationDays}
                    onChange={(e) => setDurationDays(Number(e.target.value))}
                    className="w-full px-2 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  />
                </div>
              </div>

              <div className="flex justify-end space-x-2 pt-3 border-t border-mc-border">
                <button
                  type="button"
                  onClick={() => setShowRequestModal(false)}
                  className="px-3 py-1.5 rounded bg-mc-surface text-mc-muted hover:text-mc-text"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded bg-mc-accent hover:bg-mc-accent-bright text-white font-semibold"
                >
                  Submit Exception Request
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
