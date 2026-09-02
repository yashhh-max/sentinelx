"use client";

import React, { useState } from "react";
import { CopilotAction } from "@/lib/api";
import { ArrowRight, ShieldCheck, Download, FileText, CheckCircle2, Wrench } from "lucide-react";
import Link from "next/link";

export function CopilotActionCard({
  action,
  onActionTrigger
}: {
  action: CopilotAction;
  onActionTrigger?: (action: CopilotAction) => void;
}) {
  const [executed, setExecuted] = useState(false);

  const handleClick = () => {
    setExecuted(true);
    if (onActionTrigger) {
      onActionTrigger(action);
    }
  };

  if (action.action_type === "DOWNLOAD_REPORT" && action.payload?.download_url) {
    return (
      <a
        href={`http://localhost:8000${action.payload.download_url}`}
        target="_blank"
        rel="noreferrer"
        className="inline-flex items-center space-x-2 px-3.5 py-2 rounded-sm bg-mc-accent hover:bg-mc-accent2 text-mc-text text-xs font-mono tracking-wider uppercase transition-all shadow-md"
      >
        <Download className="w-3.5 h-3.5" />
        <span>{action.label}</span>
      </a>
    );
  }

  if (action.action_type === "REQUEST_APPROVAL") {
    return (
      <button
        onClick={handleClick}
        disabled={executed}
        className={`inline-flex items-center space-x-2 px-3.5 py-2 rounded-sm text-xs font-mono tracking-wider uppercase transition-all border ${
          executed
            ? "bg-mc-pass-bg border-mc-pass-fg/40 text-mc-pass-fg cursor-default"
            : "bg-mc-panel hover:bg-mc-surface border-mc-accent/60 text-mc-accent hover:text-mc-text shadow-sm"
        }`}
      >
        {executed ? <CheckCircle2 className="w-3.5 h-3.5" /> : <ShieldCheck className="w-3.5 h-3.5" />}
        <span>{executed ? "Approval Queued for SecOps" : action.label}</span>
      </button>
    );
  }

  if (action.action_type === "VIEW_REMEDIATION") {
    return (
      <Link
        href="/workflow"
        className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-sm bg-mc-surface hover:bg-mc-panel border border-mc-border text-mc-text text-xs font-mono tracking-wider uppercase transition-colors"
      >
        <Wrench className="w-3.5 h-3.5 text-mc-accent" />
        <span>{action.label}</span>
        <ArrowRight className="w-3 h-3 text-mc-muted" />
      </Link>
    );
  }

  return (
    <button
      onClick={handleClick}
      className="inline-flex items-center space-x-2 px-3 py-1.5 rounded-sm bg-mc-surface hover:bg-mc-panel border border-mc-border text-mc-text text-xs font-mono tracking-wider uppercase transition-colors"
    >
      <FileText className="w-3.5 h-3.5 text-mc-accent" />
      <span>{action.label}</span>
      <ArrowRight className="w-3 h-3 text-mc-muted" />
    </button>
  );
}
