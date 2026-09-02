"use client";

import React from "react";
import { CopilotChatResponse } from "@/lib/api";
import { ToolExecutionTrace } from "./ToolExecution";
import { EvidenceCitationCard } from "./EvidenceCitation";
import { CopilotActionCard } from "./ActionCard";
import { Bot, User, ShieldCheck, Cpu } from "lucide-react";

export interface MessageItem {
  id: string;
  role: "user" | "copilot" | "system";
  content: string;
  data?: Partial<CopilotChatResponse>;
  timestamp: string;
}

export function ChatMessage({ message }: { message: MessageItem }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex flex-col space-y-2 ${isUser ? "items-end" : "items-start"}`}>
      {/* Header bar */}
      <div className="flex items-center space-x-2 text-[10px] font-mono text-mc-muted uppercase tracking-wider px-1">
        {isUser ? (
          <>
            <span>SecOps Admin</span>
            <User className="w-3 h-3 text-mc-accent" />
          </>
        ) : (
          <>
            <Bot className="w-3.5 h-3.5 text-mc-accent" />
            <span className="text-mc-text font-semibold">SentinelX Copilot</span>
            {message.data?.provider_used && (
              <span className="flex items-center space-x-1 text-[9px] px-1.5 py-0.2 rounded-sm bg-mc-bg border border-mc-border text-mc-accent">
                <Cpu className="w-2.5 h-2.5" />
                <span>{message.data.provider_used === "nvidia" ? "Nemotron 3 Ultra" : "Local Grounding Engine"}</span>
              </span>
            )}
            {message.data?.confidence && (
              <span
                className={`text-[9px] px-1.5 py-0.2 rounded-sm font-bold uppercase tracking-widest ${
                  message.data.confidence === "HIGH"
                    ? "bg-mc-pass-bg text-mc-pass-fg border border-mc-pass-fg/30"
                    : message.data.confidence === "MEDIUM"
                    ? "bg-mc-warn-bg text-mc-warn-fg border border-mc-warn-fg/30"
                    : "bg-mc-fail-bg text-mc-fail-fg border border-mc-fail-fg/30"
                }`}
              >
                {message.data.confidence} CONFIDENCE
              </span>
            )}
          </>
        )}
      </div>

      {/* Message Body */}
      <div
        className={`max-w-[90%] rounded-md p-4 text-sm leading-relaxed ${
          isUser
            ? "bg-mc-panel border border-mc-border text-mc-text font-body"
            : "bg-mc-panel/90 border border-mc-border/80 text-mc-text/95 font-body shadow-lg"
        }`}
      >
        {/* Render formatted message text */}
        <div className="space-y-3 whitespace-pre-wrap text-xs font-body">
          {message.content.split("\n\n").map((para, i) => {
            if (para.startsWith("```")) {
              const codeLines = para.replace(/```[a-z]*/g, "").trim();
              return (
                <pre key={i} className="p-3 rounded-sm bg-mc-bg border border-mc-border font-mono text-[11px] text-mc-text overflow-x-auto">
                  <code>{codeLines}</code>
                </pre>
              );
            }
            return (
              <p key={i} className="leading-relaxed">
                {para.split("**").map((chunk, j) => (j % 2 === 1 ? <strong key={j} className="text-mc-text font-semibold">{chunk}</strong> : chunk))}
              </p>
            );
          })}
        </div>

        {/* Tool Activity Trace */}
        {message.data?.tools_used && message.data.tools_used.length > 0 && (
          <ToolExecutionTrace tools={message.data.tools_used} />
        )}

        {/* Evidence Citations */}
        {message.data?.citations && message.data.citations.length > 0 && (
          <div className="mt-3 pt-2 border-t border-mc-border space-y-2">
            <span className="text-[10px] font-mono tracking-widest text-mc-muted uppercase block">
              Evidence Citations ({message.data.citations.length})
            </span>
            <div className="space-y-1.5">
              {message.data.citations.map((c, idx) => (
                <EvidenceCitationCard key={idx} citation={c} />
              ))}
            </div>
          </div>
        )}

        {/* Available Action Buttons */}
        {message.data?.actions && message.data.actions.length > 0 && (
          <div className="mt-3 pt-2 border-t border-mc-border flex flex-wrap gap-2">
            {message.data.actions.map((act, idx) => (
              <CopilotActionCard key={idx} action={act} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
