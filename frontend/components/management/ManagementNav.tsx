"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  ShieldAlert,
  Server,
  FileCode2,
  CheckCircle2,
  Share2,
  Sliders,
  History,
  BrainCircuit,
  Cpu,
} from "lucide-react";

interface NavItem {
  href: string;
  label: string;
  icon: React.ElementType;
}

const PRIMARY_TABS: NavItem[] = [
  { href: "/management", label: "Overview", icon: LayoutDashboard },
  { href: "/management/devices", label: "Fleet Inventory", icon: Server },
  { href: "/management/policies", label: "Policies & Rules", icon: FileCode2 },
  { href: "/management/exceptions", label: "Exceptions", icon: ShieldAlert },
  { href: "/management/approvals", label: "Approvals Gate", icon: CheckCircle2 },
  { href: "/management/users", label: "Users & RBAC", icon: Sliders },
  { href: "/management/integrations", label: "Integrations & API", icon: Share2 },
  { href: "/management/learning", label: "Adaptive Learning", icon: BrainCircuit },
  { href: "/management/agents", label: "Agent Mesh", icon: Cpu },
  { href: "/management/audit-log", label: "Audit Trail", icon: History },
];

export const ManagementNav: React.FC = () => {
  const pathname = usePathname();

  return (
    <div className="border-b border-mc-border bg-mc-panel/50 backdrop-blur-sm sticky top-16 z-40 px-6 overflow-x-auto no-scrollbar">
      <div className="flex items-center space-x-1 min-w-max py-2">
        {PRIMARY_TABS.map(({ href, label, icon: Icon }) => {
          const isActive = pathname === href || (href !== "/management" && pathname?.startsWith(href));
          return (
            <Link
              key={href}
              href={href}
              className={`
                flex items-center space-x-2 px-3 py-1.5 rounded-sm text-xs font-mono font-medium transition-all duration-150
                ${
                  isActive
                    ? "bg-mc-accent/10 border border-mc-accent/40 text-mc-accent shadow-sm"
                    : "text-mc-muted hover:text-mc-text hover:bg-mc-surface/50 border border-transparent"
                }
              `}
            >
              <Icon className={`w-3.5 h-3.5 ${isActive ? "text-mc-accent" : "text-mc-muted"}`} />
              <span>{label}</span>
            </Link>
          );
        })}
      </div>
    </div>
  );
};
