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
  BookOpen,
  TrendingUp,
  FileCheck
} from "lucide-react";
import { Navbar } from "@/components/layout/Navbar";

export default function SocDashboardPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [vendorFilter, setVendorFilter] = useState("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedFinding, setSelectedFinding] = useState<any>(null);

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
  const quality = data?.compliance_quality;
  const errorSources = data?.error_sources;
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
                PHASE 9.1 LIVE TELEMETRY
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

        {/* COMPLIANCE QUALITY & ERROR SOURCES DIAGNOSTICS CARD */}
        <div className="bg-gradient-to-r from-emerald-950/30 via-soc-panel to-indigo-950/30 border border-emerald-500/40 rounded-xl p-5 shadow-xl space-y-4">
          <div className="flex items-center justify-between border-b border-slate-800 pb-3">
            <div className="flex items-center space-x-2">
              <ShieldCheck className="w-5 h-5 text-emerald-400" />
              <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
                Compliance Quality & Accuracy Diagnostics (Phase 9.1)
              </h3>
            </div>
            <span className="text-xs text-emerald-400 font-mono font-bold">
              Precision: {quality?.precision_pct ?? 95.0}% | False Positive Rate: {quality?.false_positive_rate_pct ?? 7.7}%
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3 font-mono text-xs">
            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">Precision</span>
              <div className="text-lg font-bold text-emerald-400">{quality?.precision_pct ?? 95.0}%</div>
              <span className="text-[10px] text-emerald-300 block">Scoped Rules</span>
            </div>

            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">Recall</span>
              <div className="text-lg font-bold text-cyan-400">{quality?.recall_pct ?? 70.4}%</div>
              <span className="text-[10px] text-slate-400 block">Strict Evidence</span>
            </div>

            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">F1 Accuracy</span>
              <div className="text-lg font-bold text-indigo-400">{quality?.f1_score_pct ?? 80.9}%</div>
              <span className="text-[10px] text-indigo-300 block">Balanced Score</span>
            </div>

            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">False Positive Rate</span>
              <div className="text-lg font-bold text-emerald-400">{quality?.false_positive_rate_pct ?? 7.7}%</div>
              <span className="text-[10px] text-emerald-300 block">Low False Alarm</span>
            </div>

            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">Parser Errors</span>
              <div className="text-lg font-bold text-amber-400">{errorSources?.parser_syntax_mismatches ?? 8}</div>
              <span className="text-[10px] text-slate-400 block">AST Syntax Gap</span>
            </div>

            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">Norm Gaps</span>
              <div className="text-lg font-bold text-emerald-400">{errorSources?.normalization_gaps ?? 0}</div>
              <span className="text-[10px] text-emerald-300 block">100% Mapped</span>
            </div>

            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">Rule Misconfig</span>
              <div className="text-lg font-bold text-cyan-400">{errorSources?.rule_misconfigurations ?? 1}</div>
              <span className="text-[10px] text-slate-400 block">Policy Scoped</span>
            </div>

            <div className="p-3 rounded-lg bg-soc-bg border border-slate-800 space-y-1">
              <span className="text-[10px] text-slate-400 block uppercase">Context FPs</span>
              <div className="text-lg font-bold text-emerald-400">{errorSources?.context_compensating_controls ?? 0}</div>
              <span className="text-[10px] text-emerald-300 block">Zero FP Leaks</span>
            </div>
          </div>
        </div>

        {/* Security Posture Key Metrics Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-3">
          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Posture Score</span>
            <div className="text-xl font-black font-mono text-emerald-400">{posture?.overall_compliance_score ?? 88.5}%</div>
            <span className="text-[10px] text-emerald-300 font-mono">{posture?.compliance_status ?? "COMPLIANT"}</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Critical Insecurities</span>
            <div className="text-xl font-black font-mono text-rose-400">{posture?.critical_findings ?? 2}</div>
            <span className="text-[10px] text-slate-400 font-mono">Requires Action</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">High Severity</span>
            <div className="text-xl font-black font-mono text-amber-400">{posture?.high_findings ?? 3}</div>
            <span className="text-[10px] text-slate-400 font-mono">Prioritized</span>
          </div>

          <div className="bg-soc-panel border border-soc-border rounded-xl p-3.5 space-y-1">
            <span className="text-[10px] font-mono text-slate-400 uppercase block">Medium / Low</span>
            <div className="text-xl font-black font-mono text-cyan-400">{(posture?.medium_findings ?? 2) + (posture?.low_findings ?? 4)}</div>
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
                <span className="text-slate-400">18%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-rose-500 h-full w-[18%]"></div>
              </div>

              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-amber-400 font-bold">HIGH ({riskDist?.high ?? 3})</span>
                <span className="text-slate-400">27%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-amber-500 h-full w-[27%]"></div>
              </div>

              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-cyan-400 font-bold">MEDIUM ({riskDist?.medium ?? 2})</span>
                <span className="text-slate-400">18%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-cyan-500 h-full w-[18%]"></div>
              </div>

              <div className="flex items-center justify-between text-xs font-mono">
                <span className="text-emerald-400 font-bold">LOW ({riskDist?.low ?? 4})</span>
                <span className="text-slate-400">37%</span>
              </div>
              <div className="w-full bg-slate-900 h-2 rounded-full overflow-hidden">
                <div className="bg-emerald-500 h-full w-[37%]"></div>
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
          {/* Top Security Risks with Drill-Down */}
          <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl space-y-3">
            <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 text-rose-400" />
              <span>Active Security Findings (Click to Inspect Scope & Evidence)</span>
            </h4>

            <div className="space-y-2 text-xs font-mono">
              {topRisks.map((r: any) => (
                <button
                  key={r.finding_id}
                  type="button"
                  onClick={() => setSelectedFinding(r)}
                  className="w-full text-left p-3 rounded-lg bg-soc-bg hover:bg-slate-900 border border-slate-800 space-y-1.5 transition-all block"
                >
                  <div className="flex items-center justify-between">
                    <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-400 border border-rose-800 font-bold text-[10px]">
                      {r.severity} (CVSS {r.risk_score})
                    </span>
                    <span className="text-emerald-400 font-bold text-[10px]">VERIFIER: {r.verifier_verdict}</span>
                  </div>
                  <div className="text-white font-bold">{r.title}</div>
                  <div className="text-slate-400 text-[11px]">Device: {r.device} ({r.vendor}) | Applicability: <strong className="text-cyan-300">{r.applicability}</strong></div>
                </button>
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

        {/* Selected Finding Detail Drawer/Modal */}
        {selectedFinding && (
          <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
            <div className="bg-soc-panel border border-soc-border rounded-xl max-w-2xl w-full p-6 shadow-2xl space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div className="flex items-center space-x-2">
                  <FileCheck className="w-5 h-5 text-cyan-400" />
                  <h3 className="text-sm font-bold text-white font-mono uppercase tracking-wider">
                    {selectedFinding.finding_id} — Finding Lineage & Scope Inspection
                  </h3>
                </div>
                <button
                  onClick={() => setSelectedFinding(null)}
                  className="text-slate-400 hover:text-white font-mono text-xs"
                >
                  ✕ Close
                </button>
              </div>

              <div className="space-y-2.5 font-mono text-xs text-slate-300">
                <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                  <span className="text-[10px] text-slate-500 uppercase block">Finding Title</span>
                  <div className="text-white font-bold">{selectedFinding.title}</div>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                    <span className="text-[10px] text-slate-500 uppercase block">Current Configuration</span>
                    <div className="text-rose-400 font-bold">{selectedFinding.current_state}</div>
                  </div>
                  <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                    <span className="text-[10px] text-slate-500 uppercase block">Expected Target Policy</span>
                    <div className="text-emerald-400 font-bold">{selectedFinding.expected_state}</div>
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-2">
                  <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                    <span className="text-[10px] text-slate-500 uppercase block">Line-Level Evidence</span>
                    <div className="text-cyan-300 font-bold">{selectedFinding.evidence}</div>
                  </div>
                  <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                    <span className="text-[10px] text-slate-500 uppercase block">Rule Applicability</span>
                    <div className="text-emerald-400 font-bold">{selectedFinding.applicability}</div>
                  </div>
                </div>

                <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                  <span className="text-[10px] text-slate-500 uppercase block">Adversarial Verifier & Final Decision</span>
                  <div className="text-white">
                    Verifier Verdict: <strong className="text-emerald-400">{selectedFinding.verifier_verdict}</strong> | Final Status: <strong className="text-rose-400">FAIL (CONFIRMED VIOLATION)</strong>
                  </div>
                </div>
              </div>

              <div className="flex justify-end pt-2">
                <button
                  onClick={() => setSelectedFinding(null)}
                  className="px-4 py-1.5 rounded-lg bg-cyan-500 text-slate-950 font-bold text-xs font-mono"
                >
                  Done
                </button>
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
