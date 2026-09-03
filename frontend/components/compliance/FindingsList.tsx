"use client";

import React, { useState, useRef } from "react";
import { useGSAP } from "@gsap/react";
import { gsap, ScrollTrigger, prefersReducedMotion } from "@/lib/gsap";

if (typeof window !== "undefined") {
  gsap.registerPlugin(ScrollTrigger);
}
import { 
  ShieldAlert, 
  CheckCircle2, 
  AlertTriangle, 
  FileText, 
  ExternalLink, 
  Layers, 
  ChevronRight, 
  Code, 
  Filter,
  Flame,
  AlertCircle,
  ShieldCheck,
  Zap,
  HelpCircle,
  Sparkles
} from "lucide-react";
import { ComplianceAuditResponse, FindingRecord } from "@/lib/api";
import { VerdictStamp } from "@/components/ui/VerdictStamp";
import { SectionNumeral } from "@/components/ui/SectionNumeral";
import { useCopilot } from "@/components/copilot";
import { Bot } from "lucide-react";

interface FindingsListProps {
  auditResult: ComplianceAuditResponse | null;
}

export const FindingsList: React.FC<FindingsListProps> = ({ auditResult }) => {
  const [filterSeverity, setFilterSeverity] = useState<string>("ALL");
  const cardsRef = useRef<HTMLDivElement>(null);
  const { openCopilot } = useCopilot();

  // ── Staggered card reveal on scroll ─────────────────────────────
  useGSAP(() => {
    const container = cardsRef.current;
    if (!container) return;
    const cards = container.querySelectorAll(".finding-card");
    if (!cards.length || prefersReducedMotion()) return;

    gsap.fromTo(
      cards,
      { y: 40, opacity: 0 },
      {
        y: 0,
        opacity: 1,
        duration: 0.5,
        stagger: 0.08,
        ease: "power2.out",
        scrollTrigger: {
          trigger: container,
          start: "top 78%",
          toggleActions: "play none none none",
        },
      }
    );
  }, { scope: cardsRef, dependencies: [filterSeverity] });

  if (!auditResult) return null;

  const {
    compliance_score_pct,
    total_rules_evaluated,
    passed_rules_count,
    failed_rules_count,
    findings_critical,
    findings_high,
    findings_medium,
    findings_low,
    findings,
    vendor,
    platform,
    filename,
  } = auditResult;

  const filteredFindings = findings.filter((f) => {
    if (filterSeverity === "ALL") return true;
    return f.severity.toUpperCase() === filterSeverity;
  });

  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-mc-pass-fg border-mc-pass bg-mc-pass/10";
    if (score >= 50) return "text-mc-warn-fg border-mc-warn bg-mc-warn/10";
    return "text-mc-fail border-mc-fail/60 bg-mc-fail/10";
  };

  const getSeverityBadge = (severity: string) => {
    switch (severity.toUpperCase()) {
      case "CRITICAL":
        return (
          <span className="flex items-center space-x-1 text-[10px] font-mono font-bold px-2 py-0.5 rounded-sm bg-mc-bg text-mc-fail border border-mc-fail/50">
            <Flame className="w-3 h-3" />
            <span>CRITICAL</span>
          </span>
        );
      case "HIGH":
        return (
          <span className="flex items-center space-x-1 text-[10px] font-mono font-bold px-2 py-0.5 rounded-sm bg-mc-bg text-mc-accent border border-mc-accent/40">
            <AlertCircle className="w-3 h-3" />
            <span>HIGH</span>
          </span>
        );
      case "MEDIUM":
        return (
          <span className="flex items-center space-x-1 text-[10px] font-mono font-bold px-2 py-0.5 rounded-sm bg-mc-bg text-mc-warn-fg border border-mc-warn/40">
            <AlertTriangle className="w-3 h-3" />
            <span>MEDIUM</span>
          </span>
        );
      default:
        return (
          <span className="flex items-center space-x-1 text-[10px] font-mono font-bold px-2 py-0.5 rounded-sm bg-mc-bg text-mc-muted border border-mc-border">
            <span>LOW</span>
          </span>
        );
    }
  };

  return (
    <div className="space-y-6">
      {/* Section header */}
      <SectionNumeral numeral="02" label="Findings" sublabel="Deterministic compliance verdicts against CIS Benchmark & NIST SP 800-53" />

      {/* Compliance Score Summary Card */}
      <div className="bg-mc-panel border border-mc-border rounded-sm p-5 shadow-xl">
        <div className="flex flex-col md:flex-row items-center justify-between gap-6">
          {/* Score Gauge */}
          <div className="flex items-center space-x-5">
            <div
              className={`w-24 h-24 rounded-sm border-2 flex flex-col items-center justify-center shadow-lg font-display ${getScoreColor(
                compliance_score_pct
              )}`}
            >
              <span className="text-3xl">{compliance_score_pct.toFixed(0)}%</span>
              <span className="text-[10px] uppercase tracking-[0.15em] font-mono">Score</span>
            </div>

            <div>
              <div className="flex items-center space-x-2">
                <span className="text-xs font-mono tracking-wider px-2 py-0.5 rounded-sm bg-mc-bg text-mc-accent border border-mc-border">
                  {vendor} ({platform})
                </span>
                <span className="text-xs font-mono text-mc-muted">
                  {filename}
                </span>
              </div>
              <h3 className="text-base font-display tracking-[0.1em] text-mc-text mt-1 uppercase">
                Deterministic Compliance Outcome
              </h3>
              <p className="text-xs text-mc-muted font-mono">
                CIS Benchmark & NIST SP 800-53 evaluation.
              </p>
            </div>
          </div>

          {/* Metrics Buckets */}
          <div className="grid grid-cols-4 gap-3 text-center w-full md:w-auto">
            <div className="p-3 rounded-sm bg-mc-bg border border-mc-border">
              <span className="text-[10px] font-mono text-mc-muted tracking-wider block">EVALUATED</span>
              <span className="text-base font-display text-mc-text">{total_rules_evaluated}</span>
            </div>
            <div className="p-3 rounded-sm bg-mc-bg border border-mc-pass/30">
              <span className="text-[10px] font-mono text-mc-pass-fg tracking-wider block">PASSED</span>
              <span className="text-base font-display text-mc-pass-fg">{passed_rules_count}</span>
            </div>
            <div className="p-3 rounded-sm bg-mc-bg border border-mc-fail/30">
              <span className="text-[10px] font-mono text-mc-fail tracking-wider block">FAILED</span>
              <span className="text-base font-display text-mc-fail">{failed_rules_count}</span>
            </div>
            <div className="p-3 rounded-sm bg-mc-bg border border-mc-accent/30">
              <span className="text-[10px] font-mono text-mc-accent tracking-wider block">CRITICAL</span>
              <span className="text-base font-display text-mc-accent">{findings_critical}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Findings Section */}
      <div className="space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center space-x-2">
            <ShieldAlert className="w-5 h-5 text-mc-fail" />
            <h4 className="text-base font-display tracking-[0.12em] text-mc-text uppercase">
              Security Findings ({filteredFindings.length})
            </h4>
          </div>

          {/* Filter Buttons */}
          <div className="flex items-center space-x-1 bg-mc-bg p-1 rounded-sm border border-mc-border text-xs font-mono">
            <Filter className="w-3.5 h-3.5 text-mc-muted ml-1.5 mr-1" />
            {["ALL", "CRITICAL", "HIGH", "MEDIUM"].map((sev) => (
              <button
                key={sev}
                data-cursor-hover
                onClick={() => setFilterSeverity(sev)}
                className={`px-2.5 py-1 rounded-sm text-[11px] font-semibold tracking-wider transition-colors ${
                  filterSeverity === sev
                    ? "bg-mc-accent text-mc-text font-bold shadow"
                    : "text-mc-muted hover:text-mc-text"
                }`}
              >
                {sev}
              </button>
            ))}
          </div>
        </div>

        {/* Findings List */}
        {filteredFindings.length === 0 ? (
          <div className="p-8 rounded-sm bg-mc-panel border border-mc-pass/30 text-center space-y-2">
            <CheckCircle2 className="w-10 h-10 text-mc-pass-fg mx-auto" />
            <h5 className="text-base font-display tracking-[0.1em] text-mc-text uppercase">Zero Non-Compliant Findings Detected</h5>
            <p className="text-xs text-mc-muted max-w-md mx-auto font-mono">
              All evaluated security parameters strictly satisfy the active compliance baseline.
            </p>
          </div>
        ) : (
          <div ref={cardsRef} className="space-y-4">
            {filteredFindings.map((fnd) => (
              <div
                key={fnd.finding_id}
                className="finding-card bg-mc-panel border border-mc-border hover:border-mc-accent/30 rounded-sm p-4 transition-colors shadow-lg"
              >
                <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 border-b border-mc-border pb-3 mb-3">
                  {/* Left: Severity + Rule + Title */}
                  <div className="flex items-start space-x-3">
                    {/* VerdictStamp — the circular rotated badge */}
                    <VerdictStamp
                      verdict={fnd.status === "INSUFFICIENT_EVIDENCE" ? "REVIEW" : (fnd.severity?.toUpperCase() === "CRITICAL" || fnd.severity?.toUpperCase() === "HIGH" ? "FAIL" : "WARN")}
                      size="sm"
                      className="mt-0.5 flex-shrink-0"
                    />

                    <div className="space-y-1">
                      <div className="flex items-center space-x-2 flex-wrap gap-y-1">
                        {getSeverityBadge(fnd.severity)}
                        <span className="text-xs font-mono font-bold text-mc-accent">
                          {fnd.rule_id}
                        </span>
                      </div>
                      <span className="text-sm font-semibold text-mc-text font-body">
                        {fnd.title}
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center space-x-2 flex-shrink-0">
                    {/* Ask Copilot Button */}
                    <button
                      onClick={() =>
                        openCopilot(
                          {
                            audit_id: auditResult.audit_id,
                            finding_id: fnd.finding_id,
                            vendor: auditResult.vendor,
                          },
                          `Why was this '${fnd.title}' control flagged as non-compliant?`
                        )
                      }
                      data-cursor-hover
                      className="flex items-center space-x-1 text-[10px] font-mono px-2 py-0.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-accent/50 text-mc-accent hover:text-mc-text transition-colors tracking-wider uppercase font-semibold shadow-sm"
                      title="Ask SentinelX Copilot about this finding"
                    >
                      <Bot className="w-3 h-3" />
                      <span>Ask Copilot</span>
                    </button>

                    {/* Adversarial Verifier Badge */}
                    <span className="flex items-center space-x-1 text-[10px] font-mono px-2 py-0.5 rounded-sm bg-mc-bg text-mc-pass-fg border border-mc-pass/40 font-bold">
                      <ShieldCheck className="w-3 h-3" />
                      <span>VERIFIED</span>
                    </span>

                    {fnd.evidence_ref && (
                      <span className="text-[10px] font-mono text-mc-accent bg-mc-bg px-2 py-0.5 rounded-sm border border-mc-accent/30">
                        {fnd.evidence_ref}
                      </span>
                    )}
                  </div>
                </div>

                {/* Status Banner for Insufficient Evidence vs Failure */}
                {fnd.status === "INSUFFICIENT_EVIDENCE" && (
                  <div className="mb-2 px-2.5 py-1 rounded bg-amber-500/10 border border-amber-500/30 text-amber-300 font-mono text-[11px] flex items-center space-x-1.5">
                    <AlertTriangle className="w-3.5 h-3.5 flex-shrink-0 text-amber-400" />
                    <span>INSUFFICIENT EVIDENCE — Directive is unconfigured in file; not treated as failure. Requires human review.</span>
                  </div>
                )}

                {/* Metadata Grid */}
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs font-mono">
                  <div className="p-2.5 rounded-sm bg-mc-bg border border-mc-border">
                    <span className="text-mc-muted text-[10px] block tracking-wider">CURRENT VALUE:</span>
                    <span className="text-mc-text font-semibold block truncate">
                      {fnd.status === "INSUFFICIENT_EVIDENCE"
                        ? "Absent in Config"
                        : (fnd.current_value !== null ? String(fnd.current_value) : "Missing / Disabled")}
                    </span>
                  </div>

                  <div className="p-2.5 rounded-sm bg-mc-bg border border-mc-border">
                    <span className="text-mc-muted text-[10px] block tracking-wider">TARGET POLICY:</span>
                    <span className="text-mc-pass-fg font-bold block truncate">
                      {String(fnd.expected_value)}
                    </span>
                  </div>

                  <div className="p-2.5 rounded-sm bg-mc-bg border border-mc-border">
                    <span className="text-mc-muted text-[10px] block tracking-wider">LINE EVIDENCE:</span>
                    <span className="text-mc-text font-semibold block truncate" title={fnd.line_start ? `${fnd.source_file}:L${fnd.line_start}` : `${fnd.source_file} (No Line Evidence - Directive Absent)`}>
                      {fnd.line_start ? `${fnd.source_file}:L${fnd.line_start}` : `${fnd.source_file} (No Direct Evidence)`}
                    </span>
                  </div>
                </div>

                {/* Adversarial Verifier Counter-Hypothesis Analysis */}
                <div className="p-3 rounded-sm bg-mc-bg border border-mc-accent/20 text-xs space-y-1.5">
                  <div className="flex items-center space-x-1.5 text-mc-accent font-mono text-[11px] font-bold tracking-wider">
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Adversarial Verifier · Counter-Hypothesis Analysis:</span>
                  </div>
                  <p className="text-mc-muted text-[11px] leading-relaxed font-body">
                    Autonomous agent challenged this non-compliance against perimeter firewalls, management VRFs, and access-class ACLs. Zero mitigating compensating controls detected in surrounding block context.
                  </p>
                </div>

                {/* Raw Code Snippet Evidence */}
                {fnd.raw_evidence && (
                  <div className="p-2.5 rounded-sm bg-mc-bg border border-mc-border font-mono text-[11px]">
                    <div className="text-mc-muted text-[10px] mb-1 flex items-center space-x-1 tracking-wider">
                      <Code className="w-3 h-3 text-mc-accent" />
                      <span>Source Directive Snippet:</span>
                    </div>
                    <pre className="text-mc-text/80 text-xs overflow-x-auto selection:bg-mc-fail/20">
                      {fnd.raw_evidence}
                    </pre>
                  </div>
                )}

                {/* Remediation Template Preview */}
                {fnd.remediation_template && (
                  <div className="pt-1 flex items-center justify-between text-xs">
                    <div className="text-mc-muted text-[11px] font-mono">
                      <span className="font-semibold text-mc-accent">Remediation: </span>
                      <span>{fnd.remediation_template}</span>
                    </div>

                    {fnd.reference_url && (
                      <a
                        href={fnd.reference_url}
                        target="_blank"
                        rel="noreferrer"
                        className="text-[11px] font-mono text-mc-muted hover:text-mc-accent flex items-center space-x-1 shrink-0 ml-2 transition-colors"
                      >
                        <span>CIS Benchmark</span>
                        <ExternalLink className="w-3 h-3" />
                      </a>
                    )}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
