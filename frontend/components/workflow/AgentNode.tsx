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
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-sm bg-mc-bg text-mc-accent border border-mc-accent/60 animate-pulse font-mono">
            <span className="w-1.5 h-1.5 rounded-full bg-mc-accent"></span>
            <span>RUNNING</span>
          </span>
        );
      case "completed":
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-sm bg-mc-bg text-mc-pass-fg border border-mc-pass/40 font-mono">
            <CheckCircle2 className="w-3 h-3 text-mc-pass-fg" />
            <span>PASS</span>
          </span>
        );
      case "failed":
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-sm bg-mc-bg text-mc-fail border border-mc-fail/50 font-mono">
            <AlertCircle className="w-3 h-3 text-mc-fail" />
            <span>FAIL</span>
          </span>
        );
      case "waiting_approval":
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-sm bg-mc-bg text-mc-warn-fg border border-mc-warn/50 animate-bounce font-mono">
            <PauseCircle className="w-3 h-3 text-mc-warn-fg" />
            <span>APPROVAL</span>
          </span>
        );
      default:
        return (
          <span className="flex items-center space-x-1 text-[11px] px-2 py-0.5 rounded-sm bg-mc-bg text-mc-muted border border-mc-border font-mono">
            <Clock className="w-3 h-3" />
            <span>PENDING</span>
          </span>
        );
    }
  };

  const getCategoryBadge = () => {
    const cat = data.category || "analysis";
    switch (cat) {
      case "input":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-bg text-mc-muted border border-mc-border font-mono uppercase font-bold">
            <FileInput className="w-2.5 h-2.5" />
            <span>Input</span>
          </span>
        );
      case "analysis":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-bg text-mc-muted border border-mc-border font-mono uppercase font-bold">
            <Layers className="w-2.5 h-2.5" />
            <span>Analysis</span>
          </span>
        );
      case "security":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-bg text-mc-accent border border-mc-accent/30 font-mono uppercase font-bold">
            <Shield className="w-2.5 h-2.5" />
            <span>Security</span>
          </span>
        );
      case "learning":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-bg text-mc-warn-fg border border-mc-warn/30 font-mono uppercase font-bold">
            <GraduationCap className="w-2.5 h-2.5" />
            <span>Learning</span>
          </span>
        );
      case "output":
        return (
          <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.5 rounded-sm bg-mc-bg text-mc-pass-fg border border-mc-pass/30 font-mono uppercase font-bold">
            <FileCheck2 className="w-2.5 h-2.5" />
            <span>Output</span>
          </span>
        );
      default:
        return null;
    }
  };

  const getBorderColor = () => {
    if (selected) return "border-mc-accent ring-2 ring-mc-accent/30 shadow-xl";
    switch (data.status) {
      case "running":         return "border-mc-accent ring-1 ring-mc-accent/40 shadow-lg shadow-mc-accent/20";
      case "completed":       return "border-mc-pass/40 hover:border-mc-pass-fg/60";
      case "failed":          return "border-mc-fail/60 shadow-lg shadow-mc-fail/20";
      case "waiting_approval":return "border-mc-warn/50 shadow-lg shadow-mc-warn/20";
      default:                return "border-mc-border hover:border-mc-muted/40";
    }
  };

  return (
    <div
      className={`w-72 rounded-sm bg-mc-panel border p-3.5 transition-all cursor-pointer ${getBorderColor()}`}
    >
      {/* Input Handle (Left) */}
      <Handle
        type="target"
        position={Position.Left}
        className="w-2.5 h-2.5 !bg-mc-accent !border-2 !border-mc-bg"
      />

      {/* Node Top Header */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center space-x-2">
          <span className="w-5 h-5 rounded-sm flex items-center justify-center bg-mc-bg border border-mc-border text-[10px] font-mono font-bold text-mc-accent">
            {data.stage_number}
          </span>
          {getCategoryBadge()}
        </div>
        {getStatusBadge()}
      </div>

      {/* Node Title & Purpose */}
      <div className="mb-2.5">
        <h4 className="text-sm font-semibold text-mc-text tracking-tight leading-tight font-body">
          {data.label}
        </h4>
        <p className="text-[11px] text-mc-muted line-clamp-2 mt-1 leading-relaxed font-mono">
          {data.summary || "Ready for deterministic pipeline execution"}
        </p>
      </div>

      {/* Node Footer Metadata */}
      <div className="pt-2 border-t border-mc-border flex items-center justify-between text-[10px] font-mono text-mc-muted">
        <div className="flex items-center space-x-1">
          <Cpu className="w-3 h-3 text-mc-accent" />
          <span className="truncate max-w-[100px]">{data.provider.toUpperCase()}</span>
        </div>
        <div className="flex items-center space-x-2">
          {data.duration_ms > 0 && (
            <span className="text-mc-text font-semibold">{data.duration_ms}ms</span>
          )}
          <span className="text-mc-pass-fg font-bold">
            {(data.confidence * 100).toFixed(0)}%
          </span>
        </div>
      </div>

      {/* Output Handle (Right) */}
      <Handle
        type="source"
        position={Position.Right}
        className="w-2.5 h-2.5 !bg-mc-accent !border-2 !border-mc-bg"
      />
    </div>
  );
});

AgentNode.displayName = "AgentNode";
