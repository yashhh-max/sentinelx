"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  ShieldCheck,
  GitFork,
  BarChart3,
  PlaySquare,
  Activity,
  Bot,
  Sparkles,
  Building2,
  Terminal,
} from "lucide-react";
import { useCopilot } from "@/components/copilot";
import { CommandPalette } from "@/components/management/CommandPalette";
import { RoleSimulator } from "@/components/management/RoleSimulator";
import { NotificationsDropdown } from "@/components/management/NotificationsDropdown";

const SECOPS_LINKS = [
  { href: "/workflow", label: "Workflow", Icon: GitFork, iconClass: "text-mc-accent" },
  { href: "/soc", label: "SOC", Icon: Activity, iconClass: "text-mc-pass-fg" },
  { href: "/benchmark", label: "Benchmark", Icon: BarChart3, iconClass: "text-mc-warn-fg" },
  { href: "/replay", label: "Replay", Icon: PlaySquare, iconClass: "text-mc-accent" },
];

export const Navbar: React.FC = () => {
  const pathname = usePathname();
  const { toggleCopilot, status } = useCopilot();
  const isManagementArea = pathname?.startsWith("/management");

  return (
    <header className="h-16 border-b border-mc-border bg-mc-panel/90 backdrop-blur-sm sticky top-0 z-50 px-4 sm:px-6 flex items-center justify-between gap-4">
      {/* ── Brand & Area Switcher ──────────────────────────────────── */}
      <div className="flex items-center space-x-4 flex-shrink-0">
        <Link href="/" className="flex items-center space-x-2.5 group">
          <div className="w-8 h-8 rounded-md bg-mc-bg border border-mc-border flex items-center justify-center text-mc-accent group-hover:border-mc-accent transition-all duration-200 shadow-lg">
            <ShieldCheck className="w-4 h-4" />
          </div>
          <div>
            <div className="flex items-center space-x-1.5">
              <span className="font-display text-lg tracking-[0.12em] text-mc-text">
                SENTINEL<span className="text-mc-accent">X</span>
              </span>
              <span className="hidden xl:inline text-[9px] px-1.5 py-0.2 rounded-sm bg-mc-bg border border-mc-border font-mono text-mc-muted">
                SIH26155
              </span>
            </div>
            <p className="hidden md:block text-[9px] text-mc-muted font-mono tracking-wider">
              Teach Once. Audit Forever.
            </p>
          </div>
        </Link>

        {/* Operational Area Switcher Tabs */}
        <div className="flex items-center bg-mc-bg p-0.5 rounded-sm border border-mc-border text-xs font-mono">
          <Link
            href="/workflow"
            className={`flex items-center space-x-1.5 px-2.5 py-1 rounded-sm transition-colors ${
              !isManagementArea
                ? "bg-mc-panel text-mc-accent font-semibold shadow-xs"
                : "text-mc-muted hover:text-mc-text"
            }`}
          >
            <Terminal className="w-3 h-3" />
            <span className="hidden sm:inline">Security Operations</span>
            <span className="sm:hidden">SecOps</span>
          </Link>
          <Link
            href="/management"
            className={`flex items-center space-x-1.5 px-2.5 py-1 rounded-sm transition-colors ${
              isManagementArea
                ? "bg-mc-panel text-mc-accent font-semibold shadow-xs"
                : "text-mc-muted hover:text-mc-text"
            }`}
          >
            <Building2 className="w-3 h-3" />
            <span className="hidden sm:inline">Enterprise Management</span>
            <span className="sm:hidden">Management</span>
          </Link>
        </div>
      </div>

      {/* ── Sub-area Navigation (SecOps Links) ───────────────────────── */}
      {!isManagementArea && (
        <nav className="hidden lg:flex items-center space-x-0.5">
          {SECOPS_LINKS.map(({ href, label, Icon, iconClass }) => {
            const isActive = pathname === href || pathname?.startsWith(href);
            return (
              <Link
                key={href}
                href={href}
                className={`
                  relative flex items-center space-x-1.5 px-2.5 py-1.5 text-xs font-mono font-medium transition-all duration-150
                  ${isActive ? "text-mc-text font-semibold" : "text-mc-muted hover:text-mc-text"}
                `}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? iconClass : "text-mc-muted"}`} />
                <span>{label}</span>
                {isActive && (
                  <span className="absolute bottom-0 left-2 right-2 h-0.5 bg-mc-accent" />
                )}
              </Link>
            );
          })}
        </nav>
      )}

      {/* ── Search, RBAC Role Simulator, Notifications & Copilot ────── */}
      <div className="flex items-center space-x-2 sm:space-x-2.5 flex-shrink-0">
        {/* Global Command Palette Trigger */}
        <CommandPalette />

        {/* Live RBAC Role Simulator */}
        <RoleSimulator />

        {/* Real-time Notifications Bell */}
        <NotificationsDropdown />

        {/* Copilot Trigger */}
        <button
          onClick={toggleCopilot}
          data-cursor-hover
          className="flex items-center space-x-1.5 px-2.5 py-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-accent/50 hover:border-mc-accent text-mc-text text-xs font-mono font-semibold transition-all shadow-sm"
          title="Open SentinelX Copilot Control Plane"
        >
          <Bot className="w-3.5 h-3.5 text-mc-accent" />
          <span className="tracking-wider uppercase hidden sm:inline">Copilot</span>
          <Sparkles className="w-2.5 h-2.5 text-mc-accent/80" />
        </button>

        {/* Live Pulse Indicator */}
        <div className="relative w-2.5 h-2.5 flex-shrink-0" title="NTRO Compliance Engine Operational">
          <span className="absolute inset-0 rounded-full bg-mc-pass-fg animate-ping opacity-60" />
          <span className="relative w-2.5 h-2.5 rounded-full bg-mc-pass-fg block" />
        </div>
      </div>
    </header>
  );
};
