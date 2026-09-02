"use client";

import React, { useState } from "react";
import { EvidenceCitation } from "@/lib/api";
import { FileCode, ExternalLink, ChevronDown, ChevronUp } from "lucide-react";

export function EvidenceCitationCard({ citation }: { citation: EvidenceCitation }) {
  const [showSnippet, setShowSnippet] = useState(false);

  return (
    <div className="rounded-sm border border-mc-border bg-mc-panel p-3 text-xs font-mono space-y-2 hover:border-mc-accent/40 transition-colors">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-2">
          <FileCode className="w-3.5 h-3.5 text-mc-accent" />
          <span className="font-semibold text-mc-text">{citation.citation_text}</span>
        </div>
        {citation.evidence_ref && (
          <span className="text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-bg border border-mc-border text-mc-accent tracking-widest uppercase">
            {citation.evidence_ref}
          </span>
        )}
      </div>

      {citation.snippet && (
        <div>
          <button
            onClick={() => setShowSnippet(!showSnippet)}
            className="text-[10px] text-mc-muted hover:text-mc-accent flex items-center space-x-1 transition-colors uppercase tracking-wider"
          >
            <span>{showSnippet ? "Hide Config Snippet" : "View Raw Evidence Lines"}</span>
            {showSnippet ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
          </button>

          {showSnippet && (
            <pre className="mt-2 p-2 rounded-sm bg-mc-bg text-mc-text/80 text-[11px] overflow-x-auto border border-mc-border font-mono leading-relaxed">
              <code>{citation.snippet}</code>
            </pre>
          )}
        </div>
      )}
    </div>
  );
}
