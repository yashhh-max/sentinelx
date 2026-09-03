"use client";

import React from "react";
import { LucideIcon } from "lucide-react";

interface MetricCardProps {
  label: string;
  value: string | number;
  subtext?: string;
  icon: LucideIcon;
  trend?: {
    value: string;
    isPositive?: boolean;
  };
  accentColor?: string;
  badge?: string;
}

export const MetricCard: React.FC<MetricCardProps> = ({
  label,
  value,
  subtext,
  icon: Icon,
  trend,
  accentColor = "text-mc-accent",
  badge,
}) => {
  return (
    <div className="relative p-5 rounded-md bg-mc-panel/70 border border-mc-border hover:border-mc-border-light transition-all duration-200 shadow-md flex flex-col justify-between group">
      {/* Top row: Label & Icon */}
      <div className="flex items-center justify-between">
        <span className="text-xs font-mono tracking-wider uppercase text-mc-muted">
          {label}
        </span>
        <div className={`p-2 rounded bg-mc-bg border border-mc-border text-mc-muted group-hover:${accentColor} transition-colors`}>
          <Icon className="w-4 h-4" />
        </div>
      </div>

      {/* Middle row: Large Value */}
      <div className="mt-3 flex items-baseline justify-between">
        <div className="text-2xl lg:text-3xl font-bold font-mono tracking-tight text-mc-text">
          {value}
        </div>
        {badge && (
          <span className="text-[10px] font-mono uppercase px-2 py-0.5 rounded-sm bg-mc-bg border border-mc-border text-mc-muted">
            {badge}
          </span>
        )}
      </div>

      {/* Bottom row: Trend and Subtext */}
      <div className="mt-3 pt-3 border-t border-mc-border/40 flex items-center justify-between text-xs font-mono">
        {trend ? (
          <span
            className={`flex items-center space-x-1 ${
              trend.isPositive ? "text-emerald-400" : "text-rose-400"
            }`}
          >
            <span>{trend.isPositive ? "▲" : "▼"}</span>
            <span>{trend.value}</span>
          </span>
        ) : (
          <span className="text-mc-muted text-[11px] truncate">{subtext || "Updated in real-time"}</span>
        )}
        {trend && subtext && (
          <span className="text-mc-muted text-[10px] truncate">{subtext}</span>
        )}
      </div>
    </div>
  );
};
