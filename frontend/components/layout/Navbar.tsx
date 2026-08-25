"use client";

import React from "react";
import Link from "next/link";
import { ShieldCheck, Cpu, GitFork, BookOpen, Layers, Terminal } from "lucide-react";

export const Navbar: React.FC = () => {
  return (
    <header className="h-16 border-b border-soc-border bg-soc-panel/80 backdrop-blur sticky top-0 z-50 px-6 flex items-center justify-between">
      {/* Brand & Taglines */}
      <div className="flex items-center space-x-4">
        <Link href="/" className="flex items-center space-x-3 group">
          <div className="w-10 h-10 rounded-lg bg-cyan-950 border border-cyan-500/40 flex items-center justify-center text-cyan-400 shadow-lg shadow-cyan-500/10 group-hover:border-cyan-400 transition-all">
            <ShieldCheck className="w-6 h-6" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-mono font-black text-xl tracking-wider text-white">
                SENTINEL<span className="text-cyan-400">X</span>
              </span>
              <span className="text-xs px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 border border-cyan-800 font-mono font-medium">
                SIH26155
              </span>
            </div>
            <p className="text-[11px] text-slate-400 font-mono">
              Teach Once. Audit Forever.
            </p>
          </div>
        </Link>
      </div>

      {/* Navigation Links */}
      <nav className="flex items-center space-x-1">
        <Link
          href="/workflow"
          className="flex items-center space-x-2 px-3 py-1.5 rounded-md text-sm font-medium text-slate-300 hover:text-cyan-400 hover:bg-slate-800/60 transition-colors"
        >
          <GitFork className="w-4 h-4 text-cyan-400" />
          <span>Workflow Engine</span>
        </Link>
        <Link
          href="/"
          className="flex items-center space-x-2 px-3 py-1.5 rounded-md text-sm font-medium text-slate-300 hover:text-cyan-400 hover:bg-slate-800/60 transition-colors"
        >
          <Cpu className="w-4 h-4 text-emerald-400" />
          <span>System Overview</span>
        </Link>
      </nav>

      {/* NTRO / SIH Badge */}
      <div className="flex items-center space-x-3">
        <div className="hidden sm:flex flex-col text-right">
          <span className="text-xs font-semibold text-slate-200">NTRO Compliance Engine</span>
          <span className="text-[10px] text-emerald-400 font-mono">NVIDIA Nemotron 3 Ultra Ready</span>
        </div>
        <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse"></div>
      </div>
    </header>
  );
};
