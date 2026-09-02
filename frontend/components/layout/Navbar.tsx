"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { ShieldCheck, GitFork, BarChart3, PlaySquare, Activity, Bot, Sparkles } from "lucide-react";
import { useCopilot } from "@/components/copilot";

const NAV_LINKS = [
  { href: "/workflow",  label: "Workflow Console", Icon: GitFork,     iconClass: "text-mc-accent" },
  { href: "/soc",       label: "SOC Dashboard",    Icon: Activity,    iconClass: "text-mc-pass-fg" },
  { href: "/benchmark", label: "Benchmark Suite",  Icon: BarChart3,   iconClass: "text-mc-warn-fg" },
  { href: "/replay",    label: "Audit Replay",      Icon: PlaySquare,  iconClass: "text-mc-accent" },
];

export const Navbar: React.FC = () => {
  const pathname = usePathname();
  const { toggleCopilot, status } = useCopilot();

  return (
    <header className="h-16 border-b border-mc-border bg-mc-panel/90 backdrop-blur-sm sticky top-0 z-50 px-6 flex items-center justify-between">
      
      {/* ── Brand ──────────────────────────────────────────────────── */}
      <Link href="/" className="flex items-center space-x-3 group flex-shrink-0">
        {/* Shield icon mark */}
        <div className="w-9 h-9 rounded-md bg-mc-bg border border-mc-border flex items-center justify-center text-mc-accent group-hover:border-mc-accent transition-all duration-200 shadow-lg">
          <ShieldCheck className="w-5 h-5" />
        </div>

        {/* Wordmark */}
        <div>
          <div className="flex items-center space-x-2">
            <span className="font-display text-xl tracking-[0.12em] text-mc-text">
              SENTINEL<span className="text-mc-accent">X</span>
            </span>
            <span className="text-[10px] px-2 py-0.5 rounded-sm bg-mc-bg border border-mc-border font-mono text-mc-muted tracking-wider">
              SIH26155
            </span>
          </div>
          <p className="text-[10px] text-mc-muted font-mono tracking-wider mt-0.5">
            Teach Once. Audit Forever.
          </p>
        </div>
      </Link>

      {/* ── Navigation ─────────────────────────────────────────────── */}
      <nav className="flex items-center space-x-0.5">
        {NAV_LINKS.map(({ href, label, Icon, iconClass }) => {
          const isActive = pathname === href || (href !== "/" && pathname?.startsWith(href));
          return (
            <Link
              key={href}
              href={href}
              className={`
                relative flex items-center space-x-1.5 px-3 py-2 text-xs font-mono font-semibold transition-all duration-150
                ${isActive
                  ? "text-mc-text"
                  : "text-mc-muted hover:text-mc-text"
                }
              `}
            >
              <Icon className={`w-3.5 h-3.5 ${isActive ? iconClass : "text-mc-muted"}`} />
              <span>{label}</span>

              {/* Orange hairline underline for active state */}
              {isActive && (
                <span className="absolute bottom-0 left-2 right-2 h-px bg-mc-accent" />
              )}
            </Link>
          );
        })}
      </nav>

      {/* ── Copilot & Telemetry Controls ────────────────────────────── */}
      <div className="flex items-center space-x-3 flex-shrink-0">
        {/* Copilot Action Trigger */}
        <button
          onClick={toggleCopilot}
          data-cursor-hover
          className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-accent/50 hover:border-mc-accent text-mc-text text-xs font-mono font-semibold transition-all shadow-sm"
          title="Open SentinelX Copilot Control Plane"
        >
          <Bot className="w-3.5 h-3.5 text-mc-accent" />
          <span className="tracking-wider uppercase">Copilot</span>
          <Sparkles className="w-2.5 h-2.5 text-mc-accent/80" />
        </button>

        <div className="hidden sm:flex flex-col text-right">
          <span className="text-xs font-semibold text-mc-text tracking-wide">NTRO Compliance Engine</span>
          <span className="text-[10px] text-mc-pass-fg font-mono tracking-wider">
            {status?.nvidia_available ? "NVIDIA Nemotron 3 Ultra" : "Grounding Engine"}
          </span>
        </div>
        {/* Live pulse indicator */}
        <div className="relative w-2.5 h-2.5">
          <span className="absolute inset-0 rounded-full bg-mc-pass-fg animate-ping opacity-60" />
          <span className="relative w-2.5 h-2.5 rounded-full bg-mc-pass-fg block" />
        </div>
      </div>
    </header>
  );
};
