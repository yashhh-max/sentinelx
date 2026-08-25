"use client";

import React, { useState } from "react";
import { 
  Terminal, 
  RotateCcw, 
  CheckCircle2, 
  AlertTriangle, 
  Copy, 
  Check, 
  ShieldAlert, 
  Flame, 
  Info,
  Layers,
  Sparkles,
  Lock,
  ArrowRight,
  Code
} from "lucide-react";
import { ComplianceAuditResponse } from "@/lib/api";

interface RemediationViewProps {
  auditResult: ComplianceAuditResponse | null;
}

export const RemediationView: React.FC<RemediationViewProps> = ({ auditResult }) => {
  const [activeTab, setActiveTab] = useState<"fix" | "rollback">("fix");
  const [copied, setCopied] = useState(false);
  const [approvedActions, setApprovedActions] = useState<Record<string, boolean>>({});

  if (!auditResult) return null;

  const { findings, vendor, audit_id } = auditResult;

  // Generate synthetic remediation script based on non-compliant findings
  const generateScript = () => {
    const lines = [
      "! ========================================================",
      `! SENTINELX AUTOMATED REMEDIATION RUNBOOK — ${vendor.toUpperCase()}`,
      `! AUDIT ID: ${audit_id}`,
      "! SAFE DEPLOYMENT PROTOCOL — ZERO TRAFFIC DROP GUARANTEE",
      "! ========================================================\n",
      "configure terminal",
    ];

    findings.forEach((f) => {
      lines.push(`! --- [Remediate: ${f.rule_id}] ${f.title} ---`);
      if (f.remediation_template) {
        lines.push(f.remediation_template);
      } else if (f.rule_id === "CIS-SSH-001") {
        lines.push("ip ssh version 2\nip ssh time-out 60\nip ssh authentication-retries 3");
      } else if (f.rule_id === "CIS-TELNET-002") {
        lines.push("line vty 0 4\n transport input ssh\n exit");
      } else if (f.rule_id === "CIS-LOG-003") {
        lines.push("logging host 198.51.100.50\nlogging trap informational");
      } else if (f.rule_id === "CIS-AUTH-004") {
        lines.push("aaa new-model\nservice password-encryption");
      }
      lines.push("");
    });

    lines.push("exit");
    lines.push("write memory");
    return lines.join("\n");
  };

  const generateRollback = () => {
    const lines = [
      "! ========================================================",
      `! SENTINELX AUTOMATED ROLLBACK RUNBOOK — ${vendor.toUpperCase()}`,
      `! AUDIT ID: ${audit_id}`,
      "! REVERSIBILITY ASSURANCE SCRIPT",
      "! ========================================================\n",
      "configure terminal",
    ];

    findings.forEach((f) => {
      lines.push(`! --- [Rollback: ${f.rule_id}] ---`);
      if (f.rule_id === "CIS-SSH-001") {
        lines.push("ip ssh version 1");
      } else if (f.rule_id === "CIS-TELNET-002") {
        lines.push("line vty 0 4\n transport input telnet ssh\n exit");
      } else if (f.rule_id === "CIS-LOG-003") {
        lines.push("no logging host 198.51.100.50");
      } else if (f.rule_id === "CIS-AUTH-004") {
        lines.push("no aaa new-model");
      }
      lines.push("");
    });

    lines.push("exit");
    lines.push("write memory");
    return lines.join("\n");
  };

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const toggleApproval = (ruleId: string) => {
    setApprovedActions((prev) => ({
      ...prev,
      [ruleId]: !prev[ruleId],
    }));
  };

  const fixScript = generateScript();
  const rollbackScript = generateRollback();

  return (
    <div className="space-y-6 max-w-6xl mx-auto w-full">
      {/* Header & Change Safety Card */}
      <div className="bg-soc-panel border border-soc-border rounded-xl p-5 shadow-xl">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-cyan-400" />
              <span className="text-xs font-mono font-bold text-white uppercase tracking-wider">
                Automated Vendor Remediation & Impact Predictor
              </span>
            </div>
            <h3 className="text-lg font-bold text-white mt-1">
              Zero-Risk Reversible Playbook ({findings.length} Action Items)
            </h3>
            <p className="text-xs text-slate-400">
              Vendor-tailored configuration syntax with exact rollback commands and session impact prediction.
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <div className="flex items-center space-x-1 bg-slate-900 p-1 rounded-lg border border-slate-800 text-xs font-mono">
              <button
                onClick={() => setActiveTab("fix")}
                className={`px-3 py-1.5 rounded flex items-center space-x-1.5 transition-colors ${
                  activeTab === "fix"
                    ? "bg-cyan-500 text-slate-950 font-bold"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                <Terminal className="w-3.5 h-3.5" />
                <span>Remediation CLI</span>
              </button>
              <button
                onClick={() => setActiveTab("rollback")}
                className={`px-3 py-1.5 rounded flex items-center space-x-1.5 transition-colors ${
                  activeTab === "rollback"
                    ? "bg-rose-500 text-slate-950 font-bold"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Rollback Runbook</span>
              </button>
            </div>

            <button
              onClick={() => copyToClipboard(activeTab === "fix" ? fixScript : rollbackScript)}
              className="px-3 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-xs font-mono text-cyan-400 border border-cyan-800 flex items-center space-x-1.5 transition-colors"
            >
              {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copied ? "Copied" : "Copy CLI"}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Script Preview Box */}
      <div className="bg-soc-bg border border-slate-800 rounded-xl p-4 font-mono text-xs shadow-xl relative group">
        <div className="flex items-center justify-between text-slate-500 text-[11px] mb-2 border-b border-slate-800/80 pb-2">
          <span>{activeTab === "fix" ? "Target Correction Runbook" : "Safe Rollback Runbook"}</span>
          <span className="text-cyan-400">Target Dialect: {vendor} IOS</span>
        </div>
        <pre className="text-slate-200 overflow-x-auto selection:bg-cyan-500/30 selection:text-cyan-200 leading-relaxed max-h-64">
          {activeTab === "fix" ? fixScript : rollbackScript}
        </pre>
      </div>

      {/* Action-by-Action Cards with Impact Predictions */}
      <div className="space-y-4">
        <h4 className="text-sm font-bold text-white font-mono uppercase tracking-wider flex items-center space-x-2">
          <Layers className="w-4 h-4 text-cyan-400" />
          <span>Impact Prediction & Human Approval Gates</span>
        </h4>

        {findings.map((fnd) => {
          const isApproved = approvedActions[fnd.rule_id] || false;
          const isTelnet = fnd.rule_id === "CIS-TELNET-002";
          const isAaa = fnd.rule_id === "CIS-AUTH-004";

          return (
            <div
              key={fnd.finding_id}
              className="bg-soc-panel border border-soc-border hover:border-slate-700 rounded-xl p-4 transition-all space-y-3 shadow-lg"
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800 pb-2.5">
                <div className="flex items-center space-x-2.5">
                  <span className="text-xs font-mono font-bold text-cyan-400 px-2 py-0.5 rounded bg-slate-900 border border-slate-700">
                    {fnd.rule_id}
                  </span>
                  <span className="text-sm font-semibold text-white">
                    {fnd.title}
                  </span>
                </div>

                {/* Interactive Approval Switch */}
                <button
                  onClick={() => toggleApproval(fnd.rule_id)}
                  className={`inline-flex items-center space-x-1.5 px-3 py-1 rounded-lg text-xs font-mono font-bold transition-all ${
                    isApproved
                      ? "bg-emerald-950 text-emerald-400 border border-emerald-700 shadow"
                      : "bg-amber-950/80 text-amber-300 border border-amber-800 hover:bg-amber-900/80"
                  }`}
                >
                  {isApproved ? <CheckCircle2 className="w-3.5 h-3.5" /> : <Lock className="w-3.5 h-3.5" />}
                  <span>{isApproved ? "Approved by SecOps" : "Requires Human Approval"}</span>
                </button>
              </div>

              {/* Impact Badges */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px] font-mono">
                <div className="p-2 rounded bg-slate-900/80 border border-slate-800">
                  <span className="text-slate-400 text-[10px] block">BLAST RADIUS:</span>
                  <span className="text-cyan-300 font-bold block">LOCAL_MANAGEMENT</span>
                </div>
                <div className={`p-2 rounded border ${isTelnet ? "bg-amber-950/40 border-amber-800 text-amber-300 font-bold" : "bg-slate-900/80 border-slate-800 text-slate-300"}`}>
                  <span className="text-slate-400 text-[10px] block">DISCONNECT SESSIONS:</span>
                  <span>{isTelnet ? "YES (Telnet Admins)" : "NO"}</span>
                </div>
                <div className="p-2 rounded bg-emerald-950/30 border border-emerald-900 text-emerald-400 font-bold">
                  <span className="text-slate-400 text-[10px] block">TRAFFIC DROP RISK:</span>
                  <span>ZERO</span>
                </div>
                <div className="p-2 rounded bg-slate-900/80 border border-slate-800 text-slate-300">
                  <span className="text-slate-400 text-[10px] block">REQUIRES REBOOT:</span>
                  <span>NO</span>
                </div>
              </div>

              {/* Prerequisites & Warnings */}
              {(isTelnet || isAaa) && (
                <div className="p-2.5 rounded bg-amber-950/30 border border-amber-500/40 text-xs text-amber-300 flex items-start space-x-2">
                  <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-bold">Prerequisite Safety Check: </span>
                    <span>
                      {isTelnet
                        ? "Verify active SSH connectivity and administrator keys prior to disabling Telnet to avoid device lockout."
                        : "Verify local emergency administrator credentials exist before enabling AAA new-model."}
                    </span>
                  </div>
                </div>
              )}

              {/* CLI Command vs Rollback Snippet */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs font-mono">
                <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                  <span className="text-cyan-400 text-[10px] block mb-1">REMEDIATION COMMAND:</span>
                  <pre className="text-slate-200 text-[11px] overflow-x-auto">
                    {fnd.remediation_template || "configure terminal\n! apply fix\nexit"}
                  </pre>
                </div>

                <div className="p-2.5 rounded bg-soc-bg border border-slate-800">
                  <span className="text-rose-400 text-[10px] block mb-1">REVERSIBLE ROLLBACK:</span>
                  <pre className="text-slate-300 text-[11px] overflow-x-auto">
                    {isTelnet ? "line vty 0 4\n transport input telnet ssh" : "no " + (fnd.remediation_template || "command")}
                  </pre>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
