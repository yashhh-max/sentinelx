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
  Sparkles
} from "lucide-react";
import { WorkflowNodeData } from "@/lib/types";

type AgentNodeType = Node<WorkflowNodeData, "agentNode">;

export const AgentNode = memo(({ data, selected }: NodeProps<AgentNodeType>) => {
  const getStatusBadge = () => {
    switch (data.status) {
      case "running":
        return (
          <span className="flex items-center space-x-1 text-xs px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-400 border border-cyan-500/50 animate-pulse">
            <span className="w-1.5 h-1.5 rounded-full bg-cyan-400"></span>
            <span>Running</span>
          </span>
        );
      case "completed":
        return (
          <span className="flex items-center space-x-1 text-xs px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-500/50">
            <CheckCircle2 className="w-3 h-3" />
            <span>Passed</span>
          </span>
        );
      case "failed":
        return (
          <span className="flex items-center space-x-1 text-xs px-2 py-0.5 rounded-full bg-rose-950 text-rose-400 border border-rose-500/50">
            <AlertCircle className="w-3 h-3" />
            <span>Failed</span>
          </span>
        );
      case "waiting_approval":
        return (
          <span className="flex items-center space-x-1 text-xs px-2 py-0.5 rounded-full bg-amber-950 text-amber-400 border border-amber-500/50 animate-bounce">
            <PauseCircle className="w-3 h-3" />
            <span>Approval</span>
          </span>
        );
      default:
        return (
          <span className="flex items-center space-x-1 text-xs px-2 py-0.5 rounded-full bg-slate-900 text-slate-400 border border-slate-700">
            <Clock className="w-3 h-3" />
            <span>Pending</span>
          </span>
        );
    }
  };

  const getBorderColor = () => {
    if (selected) return "border-cyan-400 ring-2 ring-cyan-500/30";
    switch (data.status) {
      case "running":
        return "border-cyan-500 shadow-lg shadow-cyan-500/20";
      case "completed":
        return "border-emerald-500/40 hover:border-emerald-400";
      case "failed":
        return "border-rose-500/60";
      case "waiting_approval":
        return "border-amber-500/60 shadow-lg shadow-amber-500/20";
      default:
        return "border-slate-800 hover:border-slate-700";
    }
  };

  return (
    <div
      className={`w-64 rounded-xl bg-soc-panel/95 backdrop-blur border p-3.5 transition-all cursor-pointer ${getBorderColor()}`}
    >
      {/* Input Handle (Left) */}
      <Handle
        type="target"
        position={Position.Left}
        className="w-2.5 h-2.5 !bg-cyan-500 !border-2 !border-slate-950"
      />

      {/* Node Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center space-x-2">
          <span className="w-5 h-5 rounded flex items-center justify-center bg-slate-800 text-[10px] font-mono font-bold text-cyan-400">
            {data.stage_number}
          </span>
          <span className="text-xs font-mono font-medium text-slate-400 truncate max-w-[110px]">
            {data.agent_name.replace("Agent", "")}
          </span>
        </div>
        {getStatusBadge()}
      </div>

      {/* Node Title & Purpose */}
      <div className="mb-2">
        <h4 className="text-sm font-semibold text-white tracking-tight leading-tight">
          {data.label}
        </h4>
        <p className="text-[11px] text-slate-400 truncate mt-0.5">
          {data.summary || "Ready for audit execution"}
        </p>
      </div>

      {/* Node Footer Metadata */}
      <div className="pt-2 border-t border-soc-border flex items-center justify-between text-[10px] font-mono text-slate-400">
        <div className="flex items-center space-x-1">
          <Cpu className="w-3 h-3 text-cyan-400" />
          <span>{data.provider.toUpperCase()}</span>
        </div>
        <div className="flex items-center space-x-2">
          {data.duration_ms > 0 && (
            <span>{data.duration_ms}ms</span>
          )}
          <span className="text-emerald-400">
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
