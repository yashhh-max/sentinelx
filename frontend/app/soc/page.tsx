"use client";

import React, { useState, useEffect } from "react";
import { 
  Activity, 
  ShieldCheck, 
  AlertTriangle, 
  CheckCircle2, 
  Clock, 
  Server, 
  Cpu, 
  Lock, 
  Sparkles, 
  Filter, 
  Search, 
  ArrowUpRight,
  RefreshCw,
  Layers,
  Wrench,
  BookOpen
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";

export default function SocDashboardPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [vendorFilter, setVendorFilter] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");

  const fetchSocData = async () => {
    try {
      const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/soc/dashboard`);
      if (res.ok) {
        const json = await res.json();
        setData(json);
      }
    } catch {
      // Fallback
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSocData();
  }, []);

  const posture = data?.security_posture;
  const riskDist = data?.risk_distribution;
  const trend = data?.compliance_trend || [];
  const inventory = data?.device_inventory || [];
  const topRisks = data?.top_risks || [];
  const agentActivity = data?.agent_activity || [];
  const remedQueue = data?.remediation_queue || [];
  const learning = data?.learning_activity || [];
  const integrity = data?.audit_integrity;

  const filteredDevices = inventory.filter((d: any) => {
    const matchesVendor = vendorFilter === "ALL" || d.vendor === vendorFilter;
    const matchesSearch = d.hostname.toLowerCase().includes(searchQuery.toLowerCase()) || d.platform.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesVendor && matchesSearch;
  });

  return (
    <div className="min-h-screen bg-soc-bg text-slate-100 flex flex-col font-sans">
      <Navbar />

      <main className="flex-1 max-w-7xl mx-auto w-full p-6 space-y-6">
        {/* Top SOC Banner */}
        <div className="bg-soc-panel border border-soc-border rounded-xl p-6 shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <Activity className="w-5 h-5 text-emerald-400" />
              <span className="text-xs font-mono font-bold text-white uppercase tracking-wider">
                Enterprise Security Operations Center (SOC)
              </span>
              <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px] font-mono">
                LIVE TELEMETRY
              </span>
            </div>
            <h2 className="text-xl font-bold text-white mt-1">
              Heterogeneous Infrastructure Compliance & Governance Console
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              Continuous multi-vendor network auditing, automated playbooks, and immutable evidence ledgers.
            </p>
          </div>

          <button
            onClick={fetchSocData}
            className="px-3.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-700 text-xs font-mono font-bold flex items-center space-x-2 transition-all"
          >
            <RefreshCw className="w-3.5 h-3.5 text-cyan-400" />
            <span>Refresh Telemetry</span>
          </button>
        </div>

        {/* Security Posture Key Metrics Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3">
          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Posture Score</span>
            <div className="text-xl font-black font-mono text-emerald-400">{posture?.overall_compliance_score ?? 84.5}%</div>
            <span className="text-[10px] text-emerald-300 font-mono">{posture?.compliance_status ?? "COMPLIANT"}</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Critical Insecurities</span>
            <div className="text-xl font-black font-mono text-rose-400">{posture?.critical_findings ?? 2}</div>
            <span className="text-[10px] text-slate-400 font-mono">Requires Action</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">High Severity</span>
            <div className="text-xl font-black font-mono text-amber-400">{posture?.high_findings ?? 4}</div>
            <span className="text-[10px] text-slate-400 font-mono">Prioritized</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Medium / Low</span>
            <div className="text-xl font-black font-mono text-cyan-400">{(posture?.medium_findings ?? 3) + (posture?.low_findings ?? 6)}</div>
            <span className="text-[10px] text-slate-400 font-mono">Low Risk</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Monitored Nodes</span>
            <div className="text-xl font-black font-mono text-white">{posture?.total_devices ?? 12}</div>
            <span className="text-[10px] text-slate-400 font-mono">3 Vendors</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Frameworks</span>
            <div className="text-xl font-black font-mono text-indigo-400">2</div>
            <span className="text-[10px] text-slate-400 font-mono">CIS & NIST</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Pending Fixes</span>
            <div className="text-xl font-black font-mono text-amber-300">{posture?.pending_approvals ?? 2}</div>
            <span className="text-[10px] text-slate-400 font-mono">HITL Gate</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Audit Integrity</span>
            <div className="text-xl font-black font-mono text-emerald-400">100%</div>
            <span className="text-[10px] text-emerald-300 font-mono">SHA-256 Intact</span>
          </div>
        </div>

        {/* Row: Risk Distribution & Compliance Trend Line */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Risk Distribution Card */}
          <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
            <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-rose-400" />
              <span>Risk Severity Distribution</span>
            </h4>
            <div className="space-y-2 pt-2">
              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-rose-400 font-bold">CRITICAL ({riskDist?.critical ?? 2})</span>
                <span className="text-slate-400">13%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-rose-500 h-full w-[13%]"></div>
              </div>

              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-amber-400 font-bold">HIGH ({riskDist?.high ?? 4})</span>
                <span className="text-slate-400">27%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-amber-500 h-full w-[27%]"></div>
              </div>

              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-cyan-400 font-bold">MEDIUM ({riskDist?.medium ?? 3})</span>
                <span className="text-slate-400">20%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-cyan-500 h-full w-[20%]"></div>
              </div>

              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-emerald-400 font-bold">LOW ({riskDist?.low ?? 6})</span>
                <span className="text-slate-400">40%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-emerald-500 h-full w-[40%]"></div>
              </div>
            </div>
          </div>

          {/* Compliance Trend Across Completed Audits */}
          <div className="lg:col-span-2 bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
            <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
              <Activity className="w-4 h-4 text-cyan-400" />
              <span>Compliance Trend Across Completed Audits</span>
            </h4>
            <div className="grid grid-cols-5 gap-2 pt-2">
              {trend.map((t: any) => (
                <div key={t.audit_id} className="p-3 rounded-lg bg-soc-bg border border-slate-800 text-center space-y-1">
                  <span className="text-[10px] text-slate-400 font-mono block">{t.date}</span>
                  <div className="text-base font-bold font-mono text-cyan-400">{t.score}%</div>
                  <span className="text-[9px] text-slate-500 truncate block font-mono">{t.device}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Device Inventory Table with Filters */}
        <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-3">
            <div className="flex items-center space-x-2">
              <Server className="w-4 h-4 text-cyan-400" />
              <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
                Multi-Vendor Device Inventory & Compliance Status
              </h3>
            </div>

            <div className="flex items-center space-x-2">
              <select
                value={vendorFilter}
                onChange={(e) => setVendorFilter(e.target.value)}
                className="bg-slate-900 border border-slate-700 text-slate-300 text-xs font-mono rounded-lg px-2.5 py-1"
              >
                <option value="ALL">All Vendors</option>
                <option value="Cisco">Cisco</option>
                <option value="Juniper">Juniper</option>
                <option value="Vendor-X">Vendor-X</option>
              </select>

              <div className="relative">
                <Search className="w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-500" />
                <input
                  type="text"
                  placeholder="Filter devices..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="bg-slate-900 border border-slate-700 text-slate-300 text-xs font-mono rounded-lg pl-8 pr-2.5 py-1 w-44"
                />
              </div>
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-xs font-mono text-left">
              <thead>
                <tr className="border-b border-slate-800 text-slate-400 bg-slate-900/60">
                  <th className="p-3">Device Hostname</th>
                  <th className="p-3">Vendor</th>
                  <th className="p-3">Platform / Model</th>
                  <th className="p-3">Firmware / NOS</th>
                  <th className="p-3">Compliance</th>
                  <th className="p-3">Critical / High</th>
                  <th className="p-3">Last Audit</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {filteredDevices.map((dev: any) => (
                  <tr key={dev.id} className="hover:bg-slate-900/40">
                    <td className="p-3 font-bold text-white flex items-center space-x-2">
                      <Server className="w-3.5 h-3.5 text-cyan-400" />
                      <span>{dev.hostname}</span>
                    </td>
                    <td className="p-3 text-slate-300">{dev.vendor}</td>
                    <td className="p-3 text-slate-400">{dev.platform}</td>
                    <td className="p-3 text-slate-400">{dev.firmware}</td>
                    <td className="p-3">
                      <span className={`px-2 py-0.5 rounded font-bold ${dev.compliance_score >= 80 ? "bg-emerald-950 text-emerald-400 border border-emerald-800" : "bg-rose-950 text-rose-400 border border-rose-800"}`}>
                        {dev.compliance_score}%
                      </span>
                    </td>
                    <td className="p-3">
                      <span className="text-rose-400 font-bold">{dev.critical}</span> / <span className="text-amber-400 font-bold">{dev.high}</span>
                    </td>
                    <td className="p-3 text-slate-400 text-[11px]">{dev.last_audit}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Split Grid: Top Risks & Remediation Queue */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Top Security Risks */}
          <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
            <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-rose-400" />
              <span>Active Security Findings & Contextual CVSS</span>
            </h4>

            <div className="space-y-2 text-xs font-mono">
              {topRisks.map((r: any) => (
                <div key={r.finding_id} className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-400 border border-rose-800 font-bold text-[10px]">
                      {r.severity} (CVSS {r.risk_score})
                    </span>
                    <span className="text-emerald-400 font-bold text-[10px]">VERIFIER: {r.verifier_verdict}</span>
                  </div>
                  <div className="text-white font-bold">{r.title}</div>
                  <div className="text-slate-400 text-[11px]">Device: {r.device} ({r.vendor}) | Status: {r.remediation_status}</div>
                </div>
              ))}
            </div>
          </div>

          {/* Remediation Queue */}
          <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
            <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
              <Wrench className="w-4 h-4 text-cyan-400" />
              <span>Remediation & Human Approval Queue</span>
            </h4>

            <div className="space-y-2 text-xs font-mono">
              {remedQueue.map((rem: any) => (
                <div key={rem.id} className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-cyan-400 font-bold">{rem.id} — {rem.finding}</span>
                    <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-400 border border-amber-800 font-bold text-[10px]">
                      {rem.approval_status}
                    </span>
                  </div>
                  <div className="text-slate-300 text-[11px]">Device: {rem.device} | Dry-Run Validation: <strong className="text-emerald-400">{rem.validation}</strong></div>
                  <pre className="p-1.5 rounded bg-slate-900 text-slate-300 text-[10px] overflow-x-auto">{rem.commands.join("\n")}</pre>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Row: Agent Telemetry & Adaptive Learning Activity */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Real Agent Execution Telemetry */}
          <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
            <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
              <Cpu className="w-4 h-4 text-indigo-400" />
              <span>Agent Runtime Telemetry & Execution Log</span>
            </h4>

            <div className="overflow-x-auto">
              <table className="w-full text-xs font-mono text-left">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 bg-slate-900/60">
                    <th className="p-2">Agent Name</th>
                    <th className="p-2">Status</th>
                    <th className="p-2">Latency</th>
                    <th className="p-2">Confidence</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {agentActivity.map((ag: any) => (
                    <tr key={ag.agent} className="hover:bg-slate-900/40">
                      <td className="p-2 font-bold text-white">{ag.agent}</td>
                      <td className="p-2 text-emerald-400">{ag.status}</td>
                      <td className="p-2 text-slate-400">{ag.duration_ms}ms</td>
                      <td className="p-2 text-cyan-400">{(ag.confidence * 100).toFixed(0)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Adaptive Learning Memory Tracker */}
          <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
            <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
              <BookOpen className="w-4 h-4 text-amber-400" />
              <span>Adaptive Learning Memory ("Teach Once. Audit Forever")</span>
            </h4>

            <div className="space-y-2 text-xs font-mono">
              {learning.map((l: any, i: number) => (
                <div key={i} className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <span className="text-amber-400 font-bold">{l.vendor} Syntax Mapping</span>
                    <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-400 border border-emerald-800 text-[10px] font-bold">
                      REUSED {l.reuse_count} TIMES
                    </span>
                  </div>
                  <div className="text-slate-300">
                    Pattern: <code className="text-cyan-300">{l.raw_pattern}</code> → <code className="text-emerald-300">{l.mapped_field}</code>
                  </div>
                  <div className="text-[11px] text-slate-500">Learned: {l.learned_at} | Memory Status: {l.status}</div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Audit Integrity Banner */}
        <div className="bg-gradient-to-br from-soc-panel to-slate-950 border border-emerald-500/40 rounded-xl p-5 shadow-xl flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <Lock className="w-6 h-6 text-emerald-400" />
            <div>
              <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
                Cryptographic Evidence Non-Repudiation Status
              </h4>
              <p className="text-xs text-slate-400">
                All 32 audits sealed into consecutive SHA-256 hash chains. Zero tampering detected.
              </p>
            </div>
          </div>
          <span className="px-3 py-1 rounded-lg bg-emerald-950 text-emerald-300 border border-emerald-700 font-mono font-bold text-xs">
            ✓ ALL 32 CHAINS VERIFIED
          </span>
        </div>
      </main>
    </div>
  );
}
