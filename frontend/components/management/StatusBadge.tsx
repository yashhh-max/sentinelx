"use client";

import React from "react";

interface StatusBadgeProps {
  status: string;
  size?: "sm" | "md" | "lg";
  pulse?: boolean;
}

export const StatusBadge: React.FC<StatusBadgeProps> = ({ status, size = "md", pulse = false }) => {
  const norm = (status || "").toUpperCase();

  let colorClasses = "bg-zinc-800 text-zinc-300 border-zinc-700";
  let dotColor = "bg-zinc-400";

  switch (norm) {
    case "ACTIVE":
    case "COMPLIANT":
    case "PASS":
    case "CONNECTED":
    case "APPROVED":
    case "HEALTHY":
    case "OPERATIONAL":
      colorClasses = "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
      dotColor = "bg-emerald-400";
      break;

    case "CRITICAL":
    case "FAIL":
    case "FAILED":
    case "ERROR":
    case "REVOKED":
    case "UNHEALTHY":
      colorClasses = "bg-red-500/10 text-red-400 border-red-500/30";
      dotColor = "bg-red-400";
      break;

    case "HIGH":
    case "REJECTED":
    case "DISCONNECTED":
      colorClasses = "bg-rose-500/10 text-rose-400 border-rose-500/30";
      dotColor = "bg-rose-400";
      break;

    case "MEDIUM":
    case "WARNING":
    case "DRIFTED":
    case "NON_COMPLIANT":
      colorClasses = "bg-amber-500/10 text-amber-400 border-amber-500/30";
      dotColor = "bg-amber-400";
      break;

    case "PENDING":
    case "RUNNING":
    case "WAITING":
    case "TESTING":
      colorClasses = "bg-cyan-500/10 text-cyan-400 border-cyan-500/30";
      dotColor = "bg-cyan-400";
      break;

    case "LOW":
    case "INFO":
    case "INACTIVE":
    case "DRAFT":
    case "EXPIRED":
      colorClasses = "bg-zinc-500/10 text-zinc-400 border-zinc-500/30";
      dotColor = "bg-zinc-400";
      break;

    default:
      colorClasses = "bg-zinc-800 text-zinc-300 border-zinc-700";
      dotColor = "bg-zinc-400";
  }

  const sizeClasses = {
    sm: "text-[10px] px-2 py-0.5 space-x-1",
    md: "text-xs px-2.5 py-1 space-x-1.5",
    lg: "text-sm px-3 py-1.5 space-x-2 font-medium",
  }[size];

  return (
    <span
      className={`inline-flex items-center rounded-sm font-mono tracking-wider border font-medium ${colorClasses} ${sizeClasses}`}
    >
      <span className="relative flex h-1.5 w-1.5">
        {pulse && (
          <span
            className={`animate-ping absolute inline-flex h-full w-full rounded-full opacity-75 ${dotColor}`}
          />
        )}
        <span className={`relative inline-flex rounded-full h-1.5 w-1.5 ${dotColor}`} />
      </span>
      <span>{norm.replace("_", " ")}</span>
    </span>
  );
};
