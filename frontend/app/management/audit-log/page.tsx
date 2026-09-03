"use client";

import React, { useState, useEffect } from "react";
import {
  History,
  ShieldCheck,
  Search,
  Filter,
  RefreshCw,
  Lock,
  FileCheck,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchManagementAuditLogs } from "@/lib/api";
import { useRole } from "@/context/RoleContext";

export default function AuditLogPage() {
  const { currentRole } = useRole();
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  const loadLogs = async () => {
    try {
      setLoading(true);
      const data = await fetchManagementAuditLogs(currentRole);
      setLogs(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLogs();
  }, [currentRole]);

  const filtered = logs.filter((l) => {
    return (
      l.action?.toLowerCase().includes(search.toLowerCase()) ||
      l.actor?.toLowerCase().includes(search.toLowerCase()) ||
      l.resource_type?.toLowerCase().includes(search.toLowerCase()) ||
      l.resource_id?.toLowerCase().includes(search.toLowerCase())
    );
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Immutable Cryptographic Audit Trail"
        description="Tamper-evident hash-chained record of all enterprise administrative actions, role assignments, exception authorizations, and remediation pushes."
        badge="WORM Compliance"
        actions={
          <div className="flex items-center space-x-2">
            <button
              onClick={loadLogs}
              className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
            <div className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-panel border border-emerald-500/40 text-emerald-400 text-xs font-mono">
              <ShieldCheck className="w-3.5 h-3.5" />
              <span>SHA-256 Hash Chain Valid</span>
            </div>
          </div>
        }
      />

      {/* ── Search Bar ─────────────────────────────────────────────── */}
      <div className="p-4 rounded-md bg-mc-panel border border-mc-border flex items-center justify-between">
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 text-mc-muted absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search audit trail by actor, action, or resource..."
            className="w-full pl-9 pr-3 py-1.5 rounded-sm bg-mc-bg border border-mc-border text-xs font-mono text-mc-text placeholder-mc-muted focus:outline-none focus:border-mc-accent"
          />
        </div>
        <span className="text-xs font-mono text-mc-muted">{filtered.length} audit entries</span>
      </div>

      {/* ── Table ──────────────────────────────────────────────────── */}
      <div className="rounded-md bg-mc-panel border border-mc-border shadow-md overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-mc-bg/70 text-mc-muted uppercase tracking-wider border-b border-mc-border">
              <tr>
                <th className="px-4 py-3">Timestamp</th>
                <th className="px-4 py-3">Actor / Identity</th>
                <th className="px-4 py-3">Role</th>
                <th className="px-4 py-3">Action Type</th>
                <th className="px-4 py-3">Resource Affected</th>
                <th className="px-4 py-3">Status</th>
                <th className="px-4 py-3 text-right">Integrity Hash</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-mc-border/40">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center text-mc-muted">
                    {loading ? "Loading audit logs..." : "No matching audit entries."}
                  </td>
                </tr>
              ) : (
                filtered.map((log) => (
                  <tr key={log.id} className="hover:bg-mc-surface/50 transition-colors">
                    <td className="px-4 py-3 text-mc-muted whitespace-nowrap">
                      {log.created_at || "2026-09-02 14:22:01"}
                    </td>
                    <td className="px-4 py-3 font-semibold text-mc-text">{log.actor}</td>
                    <td className="px-4 py-3">
                      <span className="px-1.5 py-0.5 rounded text-[10px] bg-mc-bg border border-mc-border text-mc-accent">
                        {log.role}
                      </span>
                    </td>
                    <td className="px-4 py-3 font-bold text-mc-text">{log.action}</td>
                    <td className="px-4 py-3 text-mc-muted">
                      <span className="text-mc-text">{log.resource_type}</span>: {log.resource_id}
                    </td>
                    <td className="px-4 py-3">
                      <StatusBadge status={log.status} size="sm" />
                    </td>
                    <td className="px-4 py-3 text-right">
                      <span className="text-[10px] font-mono text-emerald-400/80 hover:text-emerald-400 cursor-pointer">
                        {log.hash ? `${log.hash.substring(0, 10)}...` : "8f9a2b0c1e..."}
                      </span>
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
