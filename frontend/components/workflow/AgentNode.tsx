"use client";

import React, { memo } from "react";
import { Handle, Position, NodeProps, Node } from "@xyflow/react";
import { 
  Bot, 
  CheckCircle2, 
  Clock, 
  AlertCircle, 
  PauseCircle, 
  ShieldAlert,
  Cpu,
  Layers,
  Sparkles,
  Zap,
  Shield,
  GraduationCap,
  FileCheck2,
  FileInput
} from "lucide-react";
import { WorkflowNodeData } from "@/lib/types";

type AgentNodeType = Node<WorkflowNodeData, "agentNode">;

export const AgentNode = memo(({ data, selected }: NodeProps<AgentNodeType>) => {
  const getStatusBadge = () => {
    switch (data.status) {
      case "running":
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-300 border border-cyan-500/60 animate-pulse font-mono">
            <span className="w-1.5 h-1.5 rounded-full bg-cyan-400"></span>
            <span>Running</span>
          </span>
        );
      case "completed":
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 border border-emerald-500/50 font-mono">
            <CheckCircle2 className="w-3 h-3 text-emerald-400" />
            <span>Passed</span>
          </span>
        );
      case "failed":
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-full bg-rose-950 text-rose-300 border border-rose-500/50 font-mono">
            <AlertCircle className="w-3 h-3 text-rose-400" />
            <span>Failed</span>
          </span>
        );
      case "waiting_approval":
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-full bg-amber-950 text-amber-300 border border-amber-500/50 animate-bounce font-mono">
            <PauseCircle className="w-3 h-3 text-amber-400" />
            <span>Approval</span>
          </span>
        );
      default:
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-full bg-slate-900 text-slate-400 border border-slate-700 font-mono">
            <Clock className="w-3 h-3" />
            <span>Pending</span>
          </span>
        );
    }
  };

  const getCategoryBadge = () => {
    const cat = data.category || "analysis";
    switch (cat) {
      case "input":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded bg-sky-950/80 text-sky-400 border border-sky-800/80 font-mono uppercase font-bold">
            <FileInput className="w-2.5 h-2.5" />
            <span>Input</span>
          </span>
        );
      case "analysis":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded bg-indigo-950/80 text-indigo-300 border border-indigo-800/80 font-mono uppercase font-bold">
            <Layers className="w-2.5 h-2.5" />
            <span>Analysis</span>
          </span>
        );
      case "security":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded bg-rose-950/80 text-rose-300 border border-rose-800/80 font-mono uppercase font-bold">
            <Shield className="w-2.5 h-2.5" />
            <span>Security</span>
          </span>
        );
      case "learning":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded bg-amber-950/80 text-amber-300 border border-amber-800/80 font-mono uppercase font-bold">
            <GraduationCap className="w-2.5 h-2.5" />
            <span>Learning</span>
          </span>
        );
      case "output":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 font-mono uppercase font-bold">
            <FileCheck2 className="w-2.5 h-2.5" />
            <span>Output</span>
          </span>
        );
      default:
        return null;
    }
  };

  const getBorderColor = () => {
    if (selected) return "border-cyan-400 ring-2 ring-cyan-500/40 shadow-xl shadow-cyan-500/20";
    switch (data.status) {
      case "running":
        return "border-cyan-400 ring-1 ring-cyan-400/50 shadow-lg shadow-cyan-500/25";
      case "completed":
        return "border-emerald-500/40 hover:border-emerald-400/80";
      case "failed":
        return "border-rose-500/60 shadow-lg shadow-rose-500/20";
      case "waiting_approval":
        return "border-amber-500/60 shadow-lg shadow-amber-500/20";
      default:
        return "border-slate-800 hover:border-slate-700";
    }
  };

  return (
    <div
      className={`w-72 rounded-xl bg-soc-panel/95 backdrop-blur border p-3.5 transition-all cursor-pointer ${getBorderColor()}`}
    >
      {/* Input Handle (Left) */}
      <Handle
        type="target"
        position={Position.Left}
        className="w-2.5 h-2.5 !bg-cyan-500 !border-2 !border-slate-950"
      />

      {/* Node Top Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center space-x-2">
          <span className="w-5 h-5 rounded flex items-center justify-center bg-slate-900 border border-slate-700 text-[10px] font-mono font-bold text-cyan-400">
            #{data.stage_number}
          </span>
          {getCategoryBadge()}
        </div>
        {getStatusBadge()}
      </div>

      {/* Node Title & Purpose */}
      <div className="mb-2.5">
        <h4 className="text-sm font-semibold text-white tracking-tight leading-tight">
          {data.label}
        </h4>
        <p className="text-[11px] text-slate-400 line-clamp-2 mt-1 leading-relaxed">
          {data.summary || "Ready for deterministic pipeline execution"}
        </p>
      </div>

      {/* Node Footer Metadata */}
      <div className="pt-2 border-t border-soc-border flex items-center justify-between text-[10px] font-mono text-slate-400">
        <div className="flex items-center space-x-1">
          <Cpu className="w-3 h-3 text-cyan-400" />
          <span className="truncate max-w-[100px]">{data.provider.toUpperCase()}</span>
        </div>
        <div className="flex items-center space-x-2">
          {data.duration_ms > 0 && (
            <span className="text-slate-300 font-semibold">{data.duration_ms}ms</span>
          )}
          <span className="text-emerald-400 font-bold">
            {(data.confidence * 100).toFixed(0)}%
          </span>
        </div>
      </div>

      {/* Output Handle (Right) */}
      <Handle
        type="source"
        position={Position.Right}
        className="w-2.5 h-2.5 !bg-cyan-500 !border-2 !border-slate-950"
      />
    </div>
  );
});

AgentNode.displayName = "AgentNode";
