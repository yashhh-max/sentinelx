"use client";

import React from "react";
import { useCopilot } from "./CopilotContext";
import { Bot, Sparkles } from "lucide-react";

export function FloatingCopilotButton() {
  const { toggleCopilot, isOpen, status } = useCopilot();

  if (isOpen) return null;

  return (
    <button
      onClick={toggleCopilot}
      data-cursor-hover
      className="fixed bottom-6 right-6 z-40 flex items-center space-x-2.5 px-4 py-3 rounded-full bg-mc-panel border border-mc-accent/50 hover:border-mc-accent text-mc-text shadow-2xl hover:shadow-mc-accent/20 transition-all duration-200 group hover:-translate-y-0.5"
      title="Open SentinelX Copilot (AI Control Plane)"
    >
      <div className="relative">
        <Bot className="w-5 h-5 text-mc-accent group-hover:scale-110 transition-transform" />
        <span className="absolute -top-1 -right-1 w-2 h-2 rounded-full bg-mc-pass-fg animate-pulse" />
      </div>
      <div className="flex flex-col text-left">
        <span className="font-display text-xs tracking-[0.12em] text-mc-text uppercase leading-none">
          SENTINEL<span className="text-mc-accent">X</span> COPILOT
        </span>
        <span className="font-mono text-[9px] text-mc-muted uppercase tracking-wider mt-0.5">
          {status?.nvidia_available ? "NVIDIA NEMOTRON ONLINE" : "AI CONTROL PLANE"}
        </span>
      </div>
      <Sparkles className="w-3.5 h-3.5 text-mc-accent/70 ml-1" />
    </button>
  );
}
