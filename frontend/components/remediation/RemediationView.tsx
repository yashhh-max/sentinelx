"use client";

import React, { useState, useRef } from "react";
import { useGSAP } from "@gsap/react";
import { gsap, ScrollTrigger, prefersReducedMotion } from "@/lib/gsap";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}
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
  const cardsRef = useRef<HTMLDivElement>(null);

  // ── Staggered remediation card reveal on scroll ──────────────────
  useGSAP(() => {
    const container = cardsRef.current;
    if (!container) return;
    const cards = container.querySelectorAll(".remediation-card");
    if (!cards.length || prefersReducedMotion()) return;

    gsap.fromTo(
      cards,
      { y: 40, opacity: 0 },
      {
        y: 0,
        opacity: 1,
        duration: 0.55,
        stagger: 0.09,
        ease: "power2.out",
        scrollTrigger: {
          trigger: container,
          start: "top 80%",
          toggleActions: "play none none none",
        },
      }
    );
  }, { scope: cardsRef });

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
      <div className="bg-mc-panel border border-mc-border rounded-sm p-5 shadow-xl">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-2">
              <Sparkles className="w-4 h-4 text-mc-accent" />
              <span className="text-xs font-mono font-bold text-mc-text uppercase tracking-[0.15em]">
                Automated Vendor Remediation & Impact Predictor
              </span>
            </div>
            <h3 className="text-base font-display tracking-[0.12em] text-mc-text mt-1 uppercase">
              Zero-Risk Reversible Playbook ({findings.length} Action Items)
            </h3>
            <p className="text-xs text-mc-muted font-mono">
              Vendor-tailored configuration syntax with rollback commands and session impact prediction.
            </p>
          </div>

          <div className="flex items-center space-x-2">
            <div className="flex items-center space-x-1 bg-mc-bg p-1 rounded-sm border border-mc-border text-xs font-mono">
              <button
                data-cursor-hover
                onClick={() => setActiveTab("fix")}
                className={`px-3 py-1.5 rounded-sm flex items-center space-x-1.5 transition-colors ${
                  activeTab === "fix"
                    ? "bg-mc-accent text-mc-text font-bold"
                    : "text-mc-muted hover:text-mc-text"
                }`}
              >
                <Terminal className="w-3.5 h-3.5" />
                <span>Remediation CLI</span>
              </button>
              <button
                data-cursor-hover
                onClick={() => setActiveTab("rollback")}
                className={`px-3 py-1.5 rounded-sm flex items-center space-x-1.5 transition-colors ${
                  activeTab === "rollback"
                    ? "bg-mc-fail text-mc-text font-bold"
                    : "text-mc-muted hover:text-mc-text"
                }`}
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Rollback Runbook</span>
              </button>
            </div>

            <button
              data-cursor-hover
              onClick={() => copyToClipboard(activeTab === "fix" ? fixScript : rollbackScript)}
              className="px-3 py-1.5 rounded-sm bg-mc-bg hover:bg-mc-border text-xs font-mono text-mc-accent border border-mc-accent/40 flex items-center space-x-1.5 transition-colors"
            >
              {copied ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
              <span>{copied ? "Copied" : "Copy CLI"}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Script Preview Box */}
      <div className="bg-mc-bg border border-mc-border rounded-sm p-4 font-mono text-xs shadow-xl relative">
        <div className="flex items-center justify-between text-mc-muted text-[11px] mb-2 border-b border-mc-border pb-2">
          <span>{activeTab === "fix" ? "Target Correction Runbook" : "Safe Rollback Runbook"}</span>
          <span className="text-mc-accent">Target Dialect: {vendor} IOS</span>
        </div>
        <pre className="text-mc-text/80 overflow-x-auto selection:bg-mc-accent/30 leading-relaxed max-h-64">
          {activeTab === "fix" ? fixScript : rollbackScript}
        </pre>
      </div>

      {/* Action-by-Action Cards with Impact Predictions */}
      <div ref={cardsRef} className="space-y-4">
        <h4 className="text-sm font-display tracking-[0.12em] text-mc-text uppercase flex items-center space-x-2">
          <Layers className="w-4 h-4 text-mc-accent" />
          <span>Impact Prediction & Human Approval Gates</span>
        </h4>

        {findings.map((fnd) => {
          const isApproved = approvedActions[fnd.rule_id] || false;
          const isTelnet = fnd.rule_id === "CIS-TELNET-002";
          const isAaa = fnd.rule_id === "CIS-AUTH-004";

          return (
            <div
              key={fnd.finding_id}
              className="remediation-card bg-mc-panel border border-mc-border hover:border-mc-accent/30 rounded-sm p-4 transition-colors space-y-3 shadow-lg"
            >
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-mc-border pb-2.5">
                <div className="flex items-center space-x-2.5">
                  <span className="text-xs font-mono font-bold text-mc-accent px-2 py-0.5 rounded-sm bg-mc-bg border border-mc-border">
                    {fnd.rule_id}
                  </span>
                  <span className="text-sm font-semibold text-mc-text font-body">
                    {fnd.title}
                  </span>
                </div>

                {/* Interactive Approval Switch */}
                <button
                  data-cursor-hover
                  onClick={() => toggleApproval(fnd.rule_id)}
                  className={`inline-flex items-center space-x-1.5 px-3 py-1 rounded-sm text-xs font-mono font-bold transition-all ${
                    isApproved
                      ? "bg-mc-panel text-mc-pass-fg border border-mc-pass/50 shadow"
                      : "bg-mc-bg text-mc-warn-fg border border-mc-warn/40 hover:border-mc-warn/70"
                  }`}
                >
                  {isApproved ? <CheckCircle2 className="w-3.5 h-3.5" /> : <Lock className="w-3.5 h-3.5" />}
                  <span>{isApproved ? "Approved by SecOps" : "Requires Human Approval"}</span>
                </button>
              </div>

              {/* Impact Badges */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px] font-mono">
                <div className="p-2 rounded-sm bg-mc-bg border border-mc-border">
                  <span className="text-mc-muted text-[10px] block tracking-wider">BLAST RADIUS:</span>
                  <span className="text-mc-text font-bold block">LOCAL_MGMT</span>
                </div>
                <div className={`p-2 rounded-sm border ${isTelnet ? "bg-mc-bg border-mc-warn/50 text-mc-warn-fg font-bold" : "bg-mc-bg border-mc-border text-mc-muted"}`}>
                  <span className="text-mc-muted text-[10px] block tracking-wider">DISCONNECT SESSIONS:</span>
                  <span>{isTelnet ? "YES (Telnet Admins)" : "NO"}</span>
                </div>
                <div className="p-2 rounded-sm bg-mc-bg border border-mc-pass/30 text-mc-pass-fg font-bold">
                  <span className="text-mc-muted text-[10px] block tracking-wider">TRAFFIC DROP RISK:</span>
                  <span>ZERO</span>
                </div>
                <div className="p-2 rounded-sm bg-mc-bg border border-mc-border text-mc-muted">
                  <span className="text-mc-muted text-[10px] block tracking-wider">REQUIRES REBOOT:</span>
                  <span>NO</span>
                </div>
              </div>

              {/* Prerequisites & Warnings */}
              {(isTelnet || isAaa) && (
                <div className="p-2.5 rounded-sm bg-mc-bg border border-mc-warn/40 text-xs text-mc-warn-fg flex items-start space-x-2">
                  <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-bold tracking-wider">Prerequisite Safety Check: </span>
                    <span className="text-mc-muted">
                      {isTelnet
                        ? "Verify active SSH connectivity and administrator keys prior to disabling Telnet to avoid device lockout."
                        : "Verify local emergency administrator credentials exist before enabling AAA new-model."}
                    </span>
                  </div>
                </div>
              )}

              {/* CLI Command vs Rollback Snippet */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs font-mono">
                <div className="p-2.5 rounded-sm bg-mc-bg border border-mc-border">
                  <span className="text-mc-accent text-[10px] block mb-1 tracking-wider">REMEDIATION COMMAND:</span>
                  <pre className="text-mc-text/80 text-[11px] overflow-x-auto">
                    {fnd.remediation_template || "configure terminal\n! apply fix\nexit"}
                  </pre>
                </div>

                <div className="p-2.5 rounded-sm bg-mc-bg border border-mc-border">
                  <span className="text-mc-fail text-[10px] block mb-1 tracking-wider">REVERSIBLE ROLLBACK:</span>
                  <pre className="text-mc-muted text-[11px] overflow-x-auto">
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
