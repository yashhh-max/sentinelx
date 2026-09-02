"use client";

import React, { useState } from "react";
import { ToolActivityRecord } from "@/lib/api";
import { Terminal, ChevronDown, ChevronRight, CheckCircle2, AlertCircle, ShieldAlert } from "lucide-react";

export function ToolExecutionTrace({ tools }: { tools: ToolActivityRecord[] }) {
  const [expanded, setExpanded] = useState(false);

  if (!tools || tools.length === 0) return null;

  return (
    <div className="rounded-sm border border-mc-border bg-mc-panel/70 overflow-hidden text-xs my-2">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-3 py-2 bg-mc-bg/90 hover:bg-mc-surface text-mc-muted hover:text-mc-text transition-colors font-mono"
      >
        <div className="flex items-center space-x-2">
          <Terminal className="w-3.5 h-3.5 text-mc-accent" />
          <span className="font-semibold text-[11px] uppercase tracking-wider text-mc-text">
            Copilot Activity ({tools.length} tool{tools.length > 1 ? "s" : ""})
          </span>
        </div>
        <div className="flex items-center space-x-2">
          <span className="text-[10px] text-mc-muted/70 tracking-widest">
            {tools.reduce((acc, t) => acc + (t.duration_ms || 0), 0)}ms
          </span>
          {expanded ? <ChevronDown className="w-3.5 h-3.5" /> : <ChevronRight className="w-3.5 h-3.5" />}
        </div>
      </button>

      {expanded && (
        <div className="p-3 space-y-2 font-mono bg-mc-bg/50 border-t border-mc-border divide-y divide-mc-border/40">
          {tools.map((t, idx) => (
            <div key={idx} className="pt-2 first:pt-0 space-y-1">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-1.5">
                  {t.status === "SUCCESS" && <CheckCircle2 className="w-3 h-3 text-mc-pass-fg" />}
                  {t.status === "FAILED" && <AlertCircle className="w-3 h-3 text-mc-fail-fg" />}
                  {t.status === "DENIED" && <ShieldAlert className="w-3 h-3 text-mc-warn-fg" />}
                  <span className="text-mc-accent font-semibold">{t.tool_name}()</span>
                </div>
                <span className="text-[10px] text-mc-muted">{t.duration_ms}ms</span>
              </div>
              <p className="text-[11px] text-mc-text/75 pl-4.5">{t.summary}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
