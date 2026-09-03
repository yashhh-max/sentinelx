"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Server,
  ShieldAlert,
  ShieldCheck,
  CheckCircle2,
  Share2,
  History,
  Play,
  ArrowRight,
  AlertTriangle,
  Cpu,
  Building,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { MetricCard } from "@/components/management/MetricCard";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchManagementOverview, runScheduleNow } from "@/lib/api";
import { useRole } from "@/context/RoleContext";
import { useCopilot } from "@/components/copilot";

export default function ManagementOverviewPage() {
  const { currentRole, hasPermission } = useRole();
  const { openCopilot } = useCopilot();
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [sweepTriggered, setSweepTriggered] = useState(false);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await fetchManagementOverview(currentRole);
      setData(res);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [currentRole]);

  const handleTriggerSweep = async () => {
    try {
      setSweepTriggered(true);
      await runScheduleNow("sch-cisco-nightly", currentRole);
      setTimeout(() => setSweepTriggered(false), 3000);
      loadData();
    } catch (e) {
      console.error(e);
      setSweepTriggered(false);
    }
  };

  const kpis = data?.kpis || {
    managed_devices: 5,
    compliance_posture_score: 88.4,
    critical_findings: 1,
    pending_approvals: 1,
    active_exceptions: 1,
    active_policies: 3,
    active_schedules: 2,
    connected_integrations: 3,
  };

  return (
    <div className="space-y-6">
      {/* ── Page Header ────────────────────────────────────────────── */}
      <PageHeader
        title="Enterprise Management Command"
        description="Unified governance, fleet posture, policy authoring, human-in-the-loop approvals, and platform mesh operations."
        badge="Enterprise Control Plane"
        actions={
          <div className="flex items-center space-x-2">
            <button
              onClick={loadData}
              disabled={loading}
              className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
              title="Refresh Management Telemetry"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
            <button
              onClick={() => openCopilot()}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-accent/50 text-mc-accent text-xs font-mono font-medium transition-colors"
            >
              <Sparkles className="w-3.5 h-3.5" />
              <span>Ask Copilot</span>
            </button>
            {hasPermission("schedules.manage") && (
              <button
                onClick={handleTriggerSweep}
                disabled={sweepTriggered}
                className="flex items-center space-x-1.5 px-3.5 py-1.5 rounded-sm bg-mc-accent hover:bg-mc-accent-bright text-white text-xs font-mono font-semibold transition-all shadow-md"
              >
                <Play className="w-3.5 h-3.5 fill-current" />
                <span>{sweepTriggered ? "Sweep Dispatched..." : "Trigger Fleet Audit Sweep"}</span>
              </button>
            )}
          </div>
        }
      />

      {/* ── Top Row: KPI Metric Cards ──────────────────────────────── */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3 sm:gap-4">
        <MetricCard
          label="Managed Fleet"
          value={kpis.managed_devices}
          icon={Server}
          subtext="5 Active Devices"
          accentColor="text-cyan-400"
        />
        <MetricCard
          label="Compliance Posture"
          value={`${kpis.compliance_posture_score}%`}
          icon={ShieldCheck}
          trend={{ value: "+2.4%", isPositive: true }}
          subtext="CIS / NIST benchmarks"
          accentColor="text-emerald-400"
        />
        <MetricCard
          label="Critical Findings"
          value={kpis.critical_findings}
          icon={ShieldAlert}
          subtext="Requires Mitigation"
          accentColor="text-red-400"
        />
        <MetricCard
          label="Pending Approvals"
          value={kpis.pending_approvals}
          icon={CheckCircle2}
          subtext="Remediation Gate"
          accentColor="text-amber-400"
          badge="ACTION"
        />
        <MetricCard
          label="Active Exceptions"
          value={kpis.active_exceptions}
          icon={AlertTriangle}
          subtext="Approved Risk Waivers"
          accentColor="text-purple-400"
        />
        <MetricCard
          label="SIEM / SOAR"
          value={kpis.connected_integrations}
          icon={Share2}
          subtext="Splunk, XSOAR, Jira"
          accentColor="text-blue-400"
        />
      </div>

      {/* ── Main Two-Column Layout ──────────────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: Fleet Vendors & Quick Action Hub */}
        <div className="lg:col-span-2 space-y-6">
          {/* Fleet Coverage & Multi-Vendor Posture Card */}
          <div className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md">
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="text-sm font-semibold text-mc-text font-mono uppercase tracking-wider flex items-center space-x-2">
                  <Server className="w-4 h-4 text-mc-accent" />
                  <span>Multi-Vendor Fleet Posture & Coverage</span>
                </h3>
                <p className="text-xs text-mc-muted mt-0.5">
                  Unified security language across Cisco, Juniper, and VendorX devices.
                </p>
              </div>
              <Link
                href="/management/devices"
                className="text-xs font-mono text-mc-accent hover:underline flex items-center space-x-1"
              >
                <span>View All Fleet</span>
                <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
              {/* Cisco */}
              <div className="p-4 rounded bg-mc-bg border border-mc-border flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-xs font-mono text-mc-text">Cisco Systems</span>
                    <StatusBadge status="ACTIVE" size="sm" />
                  </div>
                  <div className="mt-2 text-[11px] text-mc-muted font-sans">
                    IOS-XE & IOS-XR (3 nodes)
                  </div>
                  <div className="mt-1 text-lg font-bold font-mono text-mc-text">85.0%</div>
                </div>
                <div className="mt-3 pt-2 border-t border-mc-border/40 text-[10px] text-mc-muted font-mono flex items-center justify-between">
                  <span>Drift: Router-17</span>
                  <span className="text-amber-400">1 Warning</span>
                </div>
              </div>

              {/* Juniper */}
              <div className="p-4 rounded bg-mc-bg border border-mc-border flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-xs font-mono text-mc-text">Juniper Networks</span>
                    <StatusBadge status="COMPLIANT" size="sm" />
                  </div>
                  <div className="mt-2 text-[11px] text-mc-muted font-sans">
                    Junos OS (1 node)
                  </div>
                  <div className="mt-1 text-lg font-bold font-mono text-mc-text">100.0%</div>
                </div>
                <div className="mt-3 pt-2 border-t border-mc-border/40 text-[10px] text-mc-muted font-mono flex items-center justify-between">
                  <span>Zero Drift</span>
                  <span className="text-emerald-400">Clean</span>
                </div>
              </div>

              {/* VendorX */}
              <div className="p-4 rounded bg-mc-bg border border-mc-border flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-xs font-mono text-mc-text">VendorX Platform</span>
                    <StatusBadge status="ACTIVE" size="sm" />
                  </div>
                  <div className="mt-2 text-[11px] text-mc-muted font-sans">
                    VX-OS (Learned AST Active)
                  </div>
                  <div className="mt-1 text-lg font-bold font-mono text-mc-text">90.0%</div>
                </div>
                <div className="mt-3 pt-2 border-t border-mc-border/40 text-[10px] text-mc-muted font-mono flex items-center justify-between">
                  <span>Learned Mappings</span>
                  <span className="text-purple-400">3 Rules</span>
                </div>
              </div>
            </div>
          </div>

          {/* Quick Action Navigation Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <Link
              href="/management/approvals"
              className="p-4 rounded-md bg-mc-panel border border-mc-border hover:border-mc-accent/60 transition-all duration-200 group flex items-start space-x-3.5"
            >
              <div className="p-2.5 rounded bg-mc-bg border border-mc-border text-amber-400 group-hover:bg-amber-500/10 transition-colors">
                <CheckCircle2 className="w-5 h-5" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-semibold font-mono text-mc-text group-hover:text-mc-accent transition-colors">
                    Remediation Approval Queue
                  </h4>
                  <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-amber-500/20 text-amber-400">
                    1 Pending
                  </span>
                </div>
                <p className="text-[11px] text-mc-muted font-sans mt-1">
                  Inspect blast radius, rollback diff, and authorize automated fix for Router-17.
                </p>
              </div>
            </Link>

            <Link
              href="/management/policies"
              className="p-4 rounded-md bg-mc-panel border border-mc-border hover:border-mc-accent/60 transition-all duration-200 group flex items-start space-x-3.5"
            >
              <div className="p-2.5 rounded bg-mc-bg border border-mc-border text-emerald-400 group-hover:bg-emerald-500/10 transition-colors">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-semibold font-mono text-mc-text group-hover:text-mc-accent transition-colors">
                    Policy Studio & Simulator
                  </h4>
                  <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-mc-bg text-mc-muted">
                    CIS / NIST
                  </span>
                </div>
                <p className="text-[11px] text-mc-muted font-sans mt-1">
                  Author declarative security policies and test condition logic against router configs.
                </p>
              </div>
            </Link>

            <Link
              href="/management/exceptions"
              className="p-4 rounded-md bg-mc-panel border border-mc-border hover:border-mc-accent/60 transition-all duration-200 group flex items-start space-x-3.5"
            >
              <div className="p-2.5 rounded bg-mc-bg border border-mc-border text-purple-400 group-hover:bg-purple-500/10 transition-colors">
                <AlertTriangle className="w-5 h-5" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-semibold font-mono text-mc-text group-hover:text-mc-accent transition-colors">
                    Compliance Exceptions
                  </h4>
                  <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-mc-bg text-mc-muted">
                    1 Active
                  </span>
                </div>
                <p className="text-[11px] text-mc-muted font-sans mt-1">
                  Manage time-bound risk waivers, compensating controls, and automated expiration.
                </p>
              </div>
            </Link>

            <Link
              href="/management/integrations"
              className="p-4 rounded-md bg-mc-panel border border-mc-border hover:border-mc-accent/60 transition-all duration-200 group flex items-start space-x-3.5"
            >
              <div className="p-2.5 rounded bg-mc-bg border border-mc-border text-blue-400 group-hover:bg-blue-500/10 transition-colors">
                <Share2 className="w-5 h-5" />
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-semibold font-mono text-mc-text group-hover:text-mc-accent transition-colors">
                    Integrations & SIEM Forwarding
                  </h4>
                  <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-emerald-500/20 text-emerald-400">
                    Connected
                  </span>
                </div>
                <p className="text-[11px] text-mc-muted font-sans mt-1">
                  Splunk HEC forwarding, Cortex XSOAR playbooks, Jira issue automation & Webhooks.
                </p>
              </div>
            </Link>
          </div>
        </div>

        {/* Right Col: Recent Audit Trail & Mesh Health */}
        <div className="space-y-6">
          {/* Organization & Tenancy Box */}
          <div className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md">
            <div className="flex items-center space-x-3">
              <div className="p-2 rounded bg-mc-bg border border-mc-border text-mc-accent">
                <Building className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-xs font-semibold font-mono text-mc-text uppercase tracking-wide">
                  SentinelX Demo Corp
                </h3>
                <span className="text-[10px] font-mono text-mc-muted">ID: org-sentinelx-demo</span>
              </div>
            </div>

            <div className="mt-4 space-y-2 text-xs font-mono">
              <div className="flex items-center justify-between py-1 border-b border-mc-border/40">
                <span className="text-mc-muted">Timezone:</span>
                <span className="text-mc-text">Asia/Kolkata (IST)</span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-mc-border/40">
                <span className="text-mc-muted">Critical Threshold:</span>
                <span className="text-mc-text">Score &gt;= 8.0</span>
              </div>
              <div className="flex items-center justify-between py-1 border-b border-mc-border/40">
                <span className="text-mc-muted">Dual P1 Approval:</span>
                <span className="text-emerald-400 font-semibold">Enforced</span>
              </div>
              <div className="flex items-center justify-between py-1">
                <span className="text-mc-muted">Active Role:</span>
                <span className="text-mc-accent font-semibold">{currentRole}</span>
              </div>
            </div>
          </div>

          {/* Autonomous Agent Mesh Health */}
          <div className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <Cpu className="w-4 h-4 text-mc-accent" />
                <h4 className="text-xs font-semibold font-mono text-mc-text uppercase tracking-wider">
                  Agent Mesh Telemetry
                </h4>
              </div>
              <Link href="/management/agents" className="text-[11px] font-mono text-mc-accent hover:underline">
                Mesh Details
              </Link>
            </div>
            <p className="text-[11px] text-mc-muted font-sans mb-3">
              7 specialized agents collaborating in zero-trust mesh.
            </p>

            <div className="space-y-2">
              {[
                { name: "Parser Agent", count: "142 parsed", status: "HEALTHY" },
                { name: "Compliance Agent", count: "48 evaluations", status: "HEALTHY" },
                { name: "Adversarial Verifier", count: "14 verified", status: "HEALTHY" },
                { name: "Risk Analysis Engine", count: "100% evaluated", status: "HEALTHY" },
                { name: "Copilot Grounding Plane", count: "NVIDIA Nemotron", status: "ACTIVE" },
              ].map((agent, i) => (
                <div
                  key={i}
                  className="flex items-center justify-between p-2 rounded bg-mc-bg border border-mc-border/60 text-xs font-mono"
                >
                  <span className="text-mc-text truncate">{agent.name}</span>
                  <div className="flex items-center space-x-2">
                    <span className="text-[10px] text-mc-muted">{agent.count}</span>
                    <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Recent Governance Audit Log */}
          <div className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center space-x-2">
                <History className="w-4 h-4 text-mc-accent" />
                <h4 className="text-xs font-semibold font-mono text-mc-text uppercase tracking-wider">
                  Audit Activity
                </h4>
              </div>
              <Link href="/management/audit-log" className="text-[11px] font-mono text-mc-accent hover:underline">
                Full Trail
              </Link>
            </div>

            <div className="space-y-2.5">
              {(data?.recent_events || [
                { action: "POLICY_SIMULATED", actor: "secops-admin", role: "SECURITY_ADMIN", timestamp: "10m ago" },
                { action: "EXCEPTION_APPROVED", actor: "ciso-lead", role: "COMPLIANCE_MANAGER", timestamp: "1h ago" },
                { action: "INTEGRATION_TESTED", actor: "system", role: "SUPER_ADMIN", timestamp: "3h ago" },
              ]).map((evt: any, idx: number) => (
                <div key={idx} className="text-xs font-mono border-b border-mc-border/40 pb-2 last:border-0 last:pb-0">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-mc-text">{evt.action}</span>
                    <span className="text-[10px] text-mc-muted">{evt.timestamp}</span>
                  </div>
                  <div className="text-[10px] text-mc-muted mt-0.5 flex items-center space-x-1.5">
                    <span>By {evt.actor}</span>
                    <span>•</span>
                    <span className="text-mc-accent">{evt.role}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
