"use client";

import React, { useEffect, useRef, useState } from "react";
import { Activity, Radio, Shield, CheckCircle, AlertCircle } from "lucide-react";
import { WorkflowEvent } from "@/lib/types";

interface LiveEventFeedProps {
  events: WorkflowEvent[];
  isConnected?: boolean;
}

export const LiveEventFeed: React.FC<LiveEventFeedProps> = ({ events, isConnected = true }) => {
  const scrollRef = useRef<HTMLDivElement>(null);
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [events]);

  const formatTime = (isoString?: string) => {
    if (!isoString) return "--:--:--";
    try {
      const d = new Date(isoString);
      if (isNaN(d.getTime())) return isoString;
      return d.toLocaleTimeString([], { hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" });
    } catch {
      return isoString;
    }
  };

  const getEventBadge = (type: string) => {
    if (type.includes("STARTED")) {
      return <span className="text-cyan-400 font-mono text-[10px]">[INIT]</span>;
    } else if (type.includes("COMPLETED")) {
      return <span className="text-emerald-400 font-mono text-[10px]">[DONE]</span>;
    } else if (type.includes("FAILED")) {
      return <span className="text-rose-400 font-mono text-[10px]">[FAIL]</span>;
    } else if (type.includes("CHALLENGE") || type.includes("VERIFIER")) {
      return <span className="text-amber-400 font-mono text-[10px]">[VERIFY]</span>;
    }
    return <span className="text-slate-400 font-mono text-[10px]">[INFO]</span>;
  };

  return (
    <div className="w-80 border-l border-soc-border bg-soc-bg flex flex-col h-full font-sans">
      {/* Header */}
      <div className="p-3 border-b border-soc-border flex items-center justify-between bg-soc-panel/50">
        <div className="flex items-center space-x-2">
          <Activity className="w-4 h-4 text-cyan-400 animate-pulse" />
          <span className="text-xs font-mono font-bold text-white uppercase tracking-wider">
            Live Agent Activity
          </span>
        </div>
        <div className="flex items-center space-x-1.5 text-[10px] font-mono">
          <span className={`w-2 h-2 rounded-full ${isConnected ? "bg-emerald-400 animate-ping" : "bg-slate-500"}`} />
          <span className="text-slate-400">{isConnected ? "ONLINE" : "STANDBY"}</span>
        </div>
      </div>

      {/* Event Stream List */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto p-3 space-y-2.5">
        {events.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center p-4">
            <Radio className="w-8 h-8 text-slate-700 mb-2 animate-pulse-slow" />
            <p className="text-xs font-mono text-slate-500">
              Awaiting audit orchestration triggers...
            </p>
          </div>
        ) : (
          events.map((evt, idx) => (
            <div
              key={idx}
              className="p-2.5 rounded-lg bg-soc-panel/80 border border-soc-border hover:border-slate-700 transition-colors text-xs font-sans"
            >
              <div className="flex items-center justify-between mb-1">
                <span className="font-mono text-[11px] text-cyan-300 font-semibold">
                  {evt.agent_name.replace("Agent", "")}
                </span>
                <span className="font-mono text-[10px] text-slate-500" suppressHydrationWarning>
                  {mounted ? formatTime(evt.timestamp) : "--:--:--"}
                </span>
              </div>
              <div className="flex items-start space-x-1.5 mt-0.5">
                {getEventBadge(evt.event_type)}
                <p className="text-slate-300 text-[11px] leading-snug flex-1">
                  {evt.message}
                </p>
              </div>
              {evt.evidence_ref && (
                <div className="mt-1.5 pt-1 border-t border-slate-800/80 flex items-center justify-between text-[10px] font-mono text-emerald-400">
                  <span>Evidence Ref:</span>
                  <span>{evt.evidence_ref}</span>
                </div>
              )}
            </div>
          ))
        )}
      </div>

      {/* Stream Footer */}
      <div className="p-2 border-t border-soc-border bg-soc-panel/30 text-[10px] font-mono text-slate-500 text-center">
        {events.length} Telemetry Events Logged
      </div>
    </div>
  );
};
