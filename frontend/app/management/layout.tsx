"use client";

import React from "react";
import { ManagementNav } from "@/components/management/ManagementNav";

export default function ManagementLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="flex-1 flex flex-col bg-mc-bg min-h-[calc(100vh-4rem)]">
      {/* ── Sub-navigation bar across all 10 management domains ── */}
      <ManagementNav />

      {/* ── Main content area ── */}
      <div className="flex-1 p-6 max-w-7xl w-full mx-auto">
        {children}
      </div>
    </div>
  );
}
