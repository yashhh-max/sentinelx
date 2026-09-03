"use client";

import React, { useState, useEffect } from "react";
import {
  FileCode2,
  Plus,
  Play,
  Filter,
  CheckCircle2,
  XCircle,
  AlertCircle,
  RefreshCw,
  Sparkles,
  Sliders,
  ChevronRight,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchPolicies, createPolicy, testPolicyConditions } from "@/lib/api";
import { useRole } from "@/context/RoleContext";
import { useCopilot } from "@/components/copilot";

export default function PoliciesStudioPage() {
  const { currentRole, hasPermission } = useRole();
  const { openCopilot } = useCopilot();
  const [policies, setPolicies] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"catalog" | "simulator">("catalog");

  // Create Policy Modal
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newPolicyCode, setNewPolicyCode] = useState("CIS-NTP-001");
  const [newPolicyName, setNewPolicyName] = useState("Ensure NTP Authentication is Enabled");
  const [newFramework, setNewFramework] = useState("CIS");
  const [newSeverity, setNewSeverity] = useState("HIGH");
  const [newConditions, setNewConditions] = useState(
    JSON.stringify({ match_pattern: "^ntp authenticate", required: true }, null, 2)
  );

  // Simulator State
  const [simVendor, setSimVendor] = useState("cisco");
  const [simPolicyCode, setSimPolicyCode] = useState("CIS-SSH-001");
  const [simConditions, setSimConditions] = useState(
    JSON.stringify({ forbidden_pattern: "^ip ssh version 1" }, null, 2)
  );
  const [simConfig, setSimConfig] = useState(
    `hostname Router-17\nip domain-name sentinelx.local\nip ssh version 1\nline vty 0 4\n transport input ssh\n`
  );
  const [simResult, setSimResult] = useState<any>(null);
  const [simLoading, setSimLoading] = useState(false);

  const loadPolicies = async () => {
    try {
      setLoading(true);
      const data = await fetchPolicies(currentRole);
      setPolicies(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPolicies();
  }, [currentRole]);

  const handleCreatePolicy = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      let parsedCond = {};
      try {
        parsedCond = JSON.parse(newConditions);
      } catch (err) {
        alert("Invalid JSON for conditions");
        return;
      }

      await createPolicy(
        {
          policy_code: newPolicyCode,
          name: newPolicyName,
          description: newPolicyName,
          framework: newFramework,
          severity: newSeverity,
          vendor_scope: ["cisco", "juniper"],
          platform_scope: ["ios-xe", "junos"],
          conditions: parsedCond,
        },
        currentRole
      );
      setShowCreateModal(false);
      loadPolicies();
    } catch (err: any) {
      alert(err.message || "Failed to create policy");
    }
  };

  const handleRunSimulation = async () => {
    try {
      setSimLoading(true);
      let parsedCond = {};
      try {
        parsedCond = JSON.parse(simConditions);
      } catch (e) {
        alert("Invalid JSON in conditions");
        setSimLoading(false);
        return;
      }

      const res = await testPolicyConditions(
        {
          policy_code: simPolicyCode,
          framework: "CIS",
          vendor: simVendor,
          conditions: parsedCond,
          sample_config: simConfig,
        },
        currentRole
      );
      setSimResult(res);
    } catch (e: any) {
      console.error(e);
      alert(e.message || "Simulation failed");
    } finally {
      setSimLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Policy Studio & Rule Simulator"
        description="Author declarative compliance policies across CIS benchmarks and NIST controls. Test rules against production device configurations with instant feedback."
        badge="Policy Engine"
        actions={
          <div className="flex items-center space-x-2">
            <button
              onClick={loadPolicies}
              className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
              title="Refresh Policies"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
            {hasPermission("policies.manage") && (
              <button
                onClick={() => setShowCreateModal(true)}
                className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-accent hover:bg-mc-accent-bright text-white text-xs font-mono font-semibold transition-all shadow-sm"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Author Policy</span>
              </button>
            )}
          </div>
        }
      />

      {/* ── Tabs Header ─────────────────────────────────────────────── */}
      <div className="flex items-center space-x-2 border-b border-mc-border pb-1">
        <button
          onClick={() => setActiveTab("catalog")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "catalog"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <FileCode2 className="w-4 h-4" />
          <span>Active Policy Catalog ({policies.length})</span>
        </button>
        <button
          onClick={() => setActiveTab("simulator")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "simulator"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <Sliders className="w-4 h-4" />
          <span>Interactive Policy Simulator</span>
        </button>
      </div>

      {/* ── Tab 1: Policy Catalog ───────────────────────────────────── */}
      {activeTab === "catalog" && (
        <div className="rounded-md bg-mc-panel border border-mc-border shadow-md overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-mc-bg/70 text-mc-muted uppercase tracking-wider border-b border-mc-border">
                <tr>
                  <th className="px-4 py-3">Code / ID</th>
                  <th className="px-4 py-3">Policy Name</th>
                  <th className="px-4 py-3">Framework</th>
                  <th className="px-4 py-3">Severity</th>
                  <th className="px-4 py-3">Vendor Scope</th>
                  <th className="px-4 py-3">Version</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-mc-border/40">
                {policies.length === 0 ? (
                  <tr>
                    <td colSpan={8} className="px-4 py-12 text-center text-mc-muted">
                      {loading ? "Loading policy catalog..." : "No policies defined yet."}
                    </td>
                  </tr>
                ) : (
                  policies.map((p) => (
                    <tr key={p.id} className="hover:bg-mc-surface/50 transition-colors">
                      <td className="px-4 py-3 font-bold text-mc-accent">{p.policy_code}</td>
                      <td className="px-4 py-3 font-semibold text-mc-text">{p.name}</td>
                      <td className="px-4 py-3">
                        <span className="px-2 py-0.5 rounded bg-mc-bg border border-mc-border text-[10px] text-mc-muted">
                          {p.framework}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <StatusBadge status={p.severity} size="sm" />
                      </td>
                      <td className="px-4 py-3 text-mc-muted uppercase">
                        {(p.vendor_scope || []).join(", ") || "ALL"}
                      </td>
                      <td className="px-4 py-3 text-mc-muted font-sans">v{p.version}.0</td>
                      <td className="px-4 py-3">
                        <StatusBadge status={p.status} size="sm" />
                      </td>
                      <td className="px-4 py-3 text-right">
                        <button
                          onClick={() => {
                            setSimPolicyCode(p.policy_code);
                            if (p.conditions) {
                              setSimConditions(JSON.stringify(p.conditions, null, 2));
                            }
                            setActiveTab("simulator");
                          }}
                          className="px-2.5 py-1 rounded bg-mc-bg border border-mc-border hover:border-mc-accent text-mc-muted hover:text-mc-accent text-[11px] transition-colors"
                        >
                          Simulate
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ── Tab 2: Policy Simulator ─────────────────────────────────── */}
      {activeTab === "simulator" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Editor Column */}
          <div className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md space-y-4 font-mono text-xs">
            <div className="flex items-center justify-between">
              <span className="font-semibold text-mc-text uppercase tracking-wider flex items-center space-x-2">
                <Sliders className="w-4 h-4 text-mc-accent" />
                <span>Rule Definition & Target Config</span>
              </span>
              <span className="text-[10px] text-mc-muted">Regex & AST evaluation</span>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-mc-muted text-[10px] mb-1">POLICY CODE</label>
                <input
                  type="text"
                  value={simPolicyCode}
                  onChange={(e) => setSimPolicyCode(e.target.value)}
                  className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>
              <div>
                <label className="block text-mc-muted text-[10px] mb-1">VENDOR SYNTAX</label>
                <select
                  value={simVendor}
                  onChange={(e) => setSimVendor(e.target.value)}
                  className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                >
                  <option value="cisco">Cisco IOS-XE / IOS-XR</option>
                  <option value="juniper">Juniper Junos OS</option>
                  <option value="vendorx">VendorX OS (Custom)</option>
                </select>
              </div>
            </div>

            <div>
              <label className="block text-mc-muted text-[10px] mb-1">CONDITIONS (JSON)</label>
              <textarea
                rows={4}
                value={simConditions}
                onChange={(e) => setSimConditions(e.target.value)}
                className="w-full p-2.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent font-mono text-[11px]"
              />
            </div>

            <div>
              <label className="block text-mc-muted text-[10px] mb-1">SAMPLE DEVICE CONFIGURATION</label>
              <textarea
                rows={6}
                value={simConfig}
                onChange={(e) => setSimConfig(e.target.value)}
                className="w-full p-2.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent font-mono text-[11px]"
              />
            </div>

            <button
              onClick={handleRunSimulation}
              disabled={simLoading}
              className="w-full py-2 rounded-sm bg-mc-accent hover:bg-mc-accent-bright text-white font-semibold flex items-center justify-center space-x-2 transition-colors shadow-sm"
            >
              <Play className="w-4 h-4 fill-current" />
              <span>{simLoading ? "Evaluating Condition..." : "Run Policy Evaluation Test"}</span>
            </button>
          </div>

          {/* Results Column */}
          <div className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md flex flex-col justify-between font-mono text-xs">
            <div>
              <div className="flex items-center justify-between mb-4">
                <span className="font-semibold text-mc-text uppercase tracking-wider flex items-center space-x-2">
                  <Sparkles className="w-4 h-4 text-mc-accent" />
                  <span>Real-Time Evaluation Results</span>
                </span>
                {simResult && (
                  <span
                    className={`px-2 py-0.5 rounded font-bold ${
                      simResult.result === "PASS"
                        ? "bg-emerald-500/20 text-emerald-400"
                        : "bg-red-500/20 text-red-400"
                    }`}
                  >
                    {simResult.result}
                  </span>
                )}
              </div>

              {simResult ? (
                <div className="space-y-4">
                  <div className="p-4 rounded bg-mc-bg border border-mc-border space-y-2">
                    <div className="text-mc-muted text-[10px]">EVALUATION OUTCOME</div>
                    <div className="text-sm font-bold text-mc-text">{simResult.message}</div>
                    <div className="text-[11px] text-mc-muted font-sans">
                      Evaluated {simResult.lines_evaluated || 10} configuration lines in {simResult.execution_ms || 1.2} ms.
                    </div>
                  </div>

                  {simResult.matched_lines && simResult.matched_lines.length > 0 && (
                    <div className="p-4 rounded bg-mc-bg border border-mc-border space-y-2">
                      <div className="text-mc-muted text-[10px]">TRIGGERING EVIDENCE LINES</div>
                      <div className="space-y-1">
                        {simResult.matched_lines.map((line: string, i: number) => (
                          <div key={i} className="p-1.5 rounded bg-mc-surface text-red-400 text-[11px]">
                            {line}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="py-20 text-center text-mc-muted space-y-2">
                  <FileCode2 className="w-8 h-8 text-mc-muted/40 mx-auto" />
                  <p>Click "Run Policy Evaluation Test" to execute condition logic against the configuration.</p>
                </div>
              )}
            </div>

            <div className="pt-4 border-t border-mc-border/60 text-[11px] text-mc-muted">
              Evaluator uses the deterministic regex and AST normalization engine identical to live audits.
            </div>
          </div>
        </div>
      )}

      {/* ── Modal: Author Policy ────────────────────────────────────── */}
      {showCreateModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div className="w-full max-w-lg rounded-lg bg-mc-panel border border-mc-border shadow-2xl p-6 space-y-4 font-mono text-xs">
            <div className="flex items-center justify-between border-b border-mc-border pb-3">
              <span className="font-bold text-sm text-mc-text uppercase">Author New Compliance Policy</span>
              <button onClick={() => setShowCreateModal(false)} className="text-mc-muted hover:text-mc-text">
                ✕
              </button>
            </div>

            <form onSubmit={handleCreatePolicy} className="space-y-3">
              <div>
                <label className="block text-mc-muted text-[10px] mb-1">POLICY CODE</label>
                <input
                  type="text"
                  required
                  value={newPolicyCode}
                  onChange={(e) => setNewPolicyCode(e.target.value)}
                  className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>
              <div>
                <label className="block text-mc-muted text-[10px] mb-1">POLICY NAME</label>
                <input
                  type="text"
                  required
                  value={newPolicyName}
                  onChange={(e) => setNewPolicyName(e.target.value)}
                  className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">FRAMEWORK</label>
                  <select
                    value={newFramework}
                    onChange={(e) => setNewFramework(e.target.value)}
                    className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  >
                    <option value="CIS">CIS Benchmark</option>
                    <option value="NIST">NIST 800-53</option>
                    <option value="CUSTOM">Internal Custom</option>
                  </select>
                </div>
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">SEVERITY</label>
                  <select
                    value={newSeverity}
                    onChange={(e) => setNewSeverity(e.target.value)}
                    className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  >
                    <option value="CRITICAL">CRITICAL</option>
                    <option value="HIGH">HIGH</option>
                    <option value="MEDIUM">MEDIUM</option>
                    <option value="LOW">LOW</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-mc-muted text-[10px] mb-1">CONDITIONS (JSON)</label>
                <textarea
                  rows={4}
                  value={newConditions}
                  onChange={(e) => setNewConditions(e.target.value)}
                  className="w-full p-2 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent font-mono text-[11px]"
                />
              </div>
              <div className="flex justify-end space-x-2 pt-3 border-t border-mc-border">
                <button
                  type="button"
                  onClick={() => setShowCreateModal(false)}
                  className="px-3 py-1.5 rounded bg-mc-surface text-mc-muted hover:text-mc-text"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded bg-mc-accent hover:bg-mc-accent-bright text-white font-semibold"
                >
                  Save Policy
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
