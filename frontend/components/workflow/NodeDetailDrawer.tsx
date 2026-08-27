"use client";

import React from "react";
import { 
  X, 
  Cpu, 
  ShieldCheck, 
  Wrench, 
  FileText, 
  CheckCircle2, 
  AlertTriangle,
  Layers,
  ArrowDownToLine,
  ArrowUpFromLine,
  Activity,
  FileCode2,
  Clock
} from "lucide-react";
import { WorkflowNodeData } from "@/lib/types";

interface NodeDetailDrawerProps {
  nodeData: WorkflowNodeData | null;
  onClose: () => void;
}

export const NodeDetailDrawer: React.FC<NodeDetailDrawerProps> = ({ nodeData, onClose }) => {
  if (!nodeData) return null;

  return (
    <div className="fixed right-0 top-16 bottom-0 w-96 max-w-full bg-soc-panel border-l border-soc-border shadow-2xl z-40 p-5 overflow-y-auto flex flex-col font-sans">
      {/* Header */}
      <div className="flex items-center justify-between pb-4 border-b border-soc-border">
        <div>
          <div className="flex items-center space-x-2">
            <span className="text-xs px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 font-mono font-semibold border border-cyan-800">
              STAGE #{nodeData.stage_number}
            </span>
            <span className="text-xs font-mono text-slate-400 uppercase">
              {nodeData.status}
            </span>
            {nodeData.category && (
              <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-900 text-slate-300 font-mono uppercase border border-slate-700">
                {nodeData.category}
              </span>
            )}
          </div>
          <h3 className="text-base font-bold text-white mt-1.5">
            {nodeData.label}
          </h3>
        </div>
        <button
          onClick={onClose}
          className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
          title="Close Inspector"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Body Content */}
      <div className="mt-4 space-y-4 flex-1">
        {/* Agent Metadata Card */}
        <div className="bg-slate-900/90 rounded-lg p-3.5 border border-slate-800 space-y-2">
          <div className="flex justify-between text-xs">
            <span className="text-slate-400">Agent Name:</span>
            <span className="font-mono text-cyan-400 font-semibold">{nodeData.agent_name}</span>
          </div>
          <div className="flex justify-between text-xs">
            <span className="text-slate-400">LLM / Engine Provider:</span>
            <span className="font-mono text-slate-200">{nodeData.provider.toUpperCase()}</span>
          </div>
          {nodeData.model && (
            <div className="flex justify-between text-xs">
              <span className="text-slate-400">Model:</span>
              <span className="font-mono text-slate-300 text-[11px] truncate max-w-[180px]">{nodeData.model}</span>
            </div>
          )}
          <div className="flex justify-between text-xs">
            <span className="text-slate-400">Execution Status:</span>
            <span className="font-mono font-bold text-emerald-400 uppercase">{nodeData.status}</span>
          </div>
          <div className="flex justify-between text-xs">
            <span className="text-slate-400">Confidence Score:</span>
            <span className="font-mono text-emerald-400 font-bold">{(nodeData.confidence * 100).toFixed(1)}%</span>
          </div>
          <div className="flex justify-between text-xs">
            <span className="text-slate-400">Execution Time:</span>
            <span className="font-mono text-cyan-300 font-bold">{nodeData.duration_ms} ms</span>
          </div>
        </div>

        {/* Explainable Decision Summary */}
        <div>
          <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 mb-1.5 flex items-center space-x-1.5">
            <ShieldCheck className="w-3.5 h-3.5 text-cyan-400" />
            <span>Decision Rationale & Purpose</span>
          </h4>
          <div className="bg-slate-900/60 rounded-lg p-3 border border-slate-800 text-xs text-slate-300 leading-relaxed">
            {nodeData.summary || "Ready for deterministic pipeline execution."}
          </div>
        </div>

        {/* Node Inputs Section */}
        <div>
          <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 mb-1.5 flex items-center space-x-1.5">
            <ArrowDownToLine className="w-3.5 h-3.5 text-sky-400" />
            <span>Node Inputs</span>
          </h4>
          <div className="bg-slate-950 rounded-lg p-3 border border-slate-800 text-xs font-mono text-sky-300 overflow-x-auto max-h-36">
            {nodeData.inputs ? (
              <pre>{JSON.stringify(nodeData.inputs, null, 2)}</pre>
            ) : (
              <span className="text-slate-500 italic">Standard pipeline input payload</span>
            )}
          </div>
        </div>

        {/* Node Outputs Section */}
        <div>
          <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 mb-1.5 flex items-center space-x-1.5">
            <ArrowUpFromLine className="w-3.5 h-3.5 text-emerald-400" />
            <span>Node Outputs</span>
          </h4>
          <div className="bg-slate-950 rounded-lg p-3 border border-slate-800 text-xs font-mono text-emerald-300 overflow-x-auto max-h-36">
            {nodeData.outputs ? (
              <pre>{JSON.stringify(nodeData.outputs, null, 2)}</pre>
            ) : (
              <span className="text-slate-500 italic">Structured results generated upon execution</span>
            )}
          </div>
        </div>

        {/* Evidence References & Findings */}
        <div>
          <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 mb-1.5 flex items-center space-x-1.5">
            <FileText className="w-3.5 h-3.5 text-amber-400" />
            <span>Linked Evidence & Findings</span>
          </h4>
          {nodeData.evidence_refs && nodeData.evidence_refs.length > 0 ? (
            <div className="flex flex-wrap gap-1.5">
              {nodeData.evidence_refs.map((ref, idx) => (
                <span
                  key={idx}
                  className="px-2 py-1 bg-amber-950/80 text-amber-300 border border-amber-800/80 rounded text-[11px] font-mono"
                >
                  {ref}
                </span>
              ))}
            </div>
          ) : (
            <div className="text-xs text-slate-500 italic bg-slate-900/30 p-2.5 rounded border border-slate-800/50">
              No evidence references recorded yet.
            </div>
          )}
        </div>

        {/* Tool Invocations */}
        {nodeData.tool_calls && nodeData.tool_calls.length > 0 && (
          <div>
            <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 mb-1.5 flex items-center space-x-1.5">
              <Wrench className="w-3.5 h-3.5 text-indigo-400" />
              <span>Deterministic Tool Calls</span>
            </h4>
            <div className="space-y-2">
              {nodeData.tool_calls.map((tool, idx) => (
                <div key={idx} className="bg-slate-900/80 p-2.5 rounded border border-slate-800 text-xs font-mono">
                  <div className="flex justify-between text-cyan-400 font-semibold mb-1">
                    <span>{tool.tool_name}</span>
                    <span className="text-[10px] text-slate-500">{tool.duration_ms}ms</span>
                  </div>
                  <p className="text-slate-400 text-[11px] font-sans">{tool.result_summary}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Error Output if any */}
        {nodeData.errors && nodeData.errors.length > 0 && (
          <div>
            <h4 className="text-xs font-mono uppercase tracking-wider text-rose-400 mb-1.5 flex items-center space-x-1.5">
              <AlertTriangle className="w-3.5 h-3.5" />
              <span>Errors & Discrepancies</span>
            </h4>
            <div className="bg-rose-950/40 border border-rose-900 p-2.5 rounded text-xs text-rose-300 font-mono">
              {nodeData.errors.join("\n")}
            </div>
          </div>
        )}
      </div>

      {/* Footer Info */}
      <div className="pt-3 border-t border-soc-border text-[10px] font-mono text-slate-500 text-center">
        SentinelX Tamper-Evident Multi-Agent Governance
      </div>
    </div>
  );
};
