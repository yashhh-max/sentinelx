"use client";

import React, { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import {
  Search,
  Server,
  ShieldAlert,
  FileCode2,
  CheckCircle2,
  Users,
  ShieldCheck,
  ArrowRight,
  Sparkles,
  Command,
  X,
} from "lucide-react";
import { unifiedSearch } from "@/lib/api";
import { useCopilot } from "@/components/copilot";

interface SearchResult {
  category: string;
  title: string;
  subtitle: string;
  href: string;
  badge: string;
}

export const CommandPalette: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();
  const { openCopilot } = useCopilot();

  // Listen for Ctrl+K or Cmd+K
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setIsOpen((prev) => !prev);
      }
      if (e.key === "Escape") {
        setIsOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  // Focus input when opened
  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 50);
    } else {
      setQuery("");
      setResults([]);
      setSelectedIndex(0);
    }
  }, [isOpen]);

  // Debounced search
  useEffect(() => {
    if (!query.trim()) {
      setResults([]);
      setLoading(false);
      return;
    }

    setLoading(true);
    const timeout = setTimeout(async () => {
      try {
        const data = await unifiedSearch(query.trim());
        setResults(data.results || []);
        setSelectedIndex(0);
      } catch (err) {
        console.error(err);
      } finally {
        setLoading(false);
      }
    }, 200);

    return () => clearTimeout(timeout);
  }, [query]);

  // Keyboard navigation through results
  const handleInputKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setSelectedIndex((prev) => (results.length > 0 ? (prev + 1) % results.length : 0));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setSelectedIndex((prev) => (results.length > 0 ? (prev - 1 + results.length) % results.length : 0));
    } else if (e.key === "Enter") {
      e.preventDefault();
      if (results[selectedIndex]) {
        handleSelect(results[selectedIndex]);
      }
    }
  };

  const handleSelect = (item: SearchResult) => {
    setIsOpen(false);
    if (item.href.startsWith("copilot:")) {
      openCopilot();
    } else {
      router.push(item.href);
    }
  };

  const getCategoryIcon = (category: string) => {
    switch (category) {
      case "DEVICES":
        return <Server className="w-4 h-4 text-cyan-400" />;
      case "FINDINGS":
        return <ShieldAlert className="w-4 h-4 text-red-400" />;
      case "POLICIES":
        return <FileCode2 className="w-4 h-4 text-emerald-400" />;
      case "APPROVALS":
        return <CheckCircle2 className="w-4 h-4 text-amber-400" />;
      case "USERS":
      case "TEAMS":
        return <Users className="w-4 h-4 text-purple-400" />;
      default:
        return <ShieldCheck className="w-4 h-4 text-mc-accent" />;
    }
  };

  const defaultShortcuts = [
    {
      category: "QUICK ACTIONS",
      title: "Security Operations Center",
      subtitle: "Live posture, radar chart, telemetry & adversarial verifications",
      href: "/soc",
      badge: "SOC",
    },
    {
      category: "QUICK ACTIONS",
      title: "Multi-Agent Compliance Workflow",
      subtitle: "Execute multi-vendor network audit with deterministic hash chain",
      href: "/workflow",
      badge: "AUDIT",
    },
    {
      category: "QUICK ACTIONS",
      title: "Pending Remediation Approvals",
      subtitle: "Review human approval gates before configuration change execution",
      href: "/management/approvals",
      badge: "GATE",
    },
    {
      category: "QUICK ACTIONS",
      title: "Ask SentinelX Copilot",
      subtitle: "Ask natural-language questions grounded in audit evidence & telemetry",
      href: "copilot:open",
      badge: "AI",
    },
  ];

  return (
    <>
      {/* Search trigger button in Navbar */}
      <button
        onClick={() => setIsOpen(true)}
        className="flex items-center space-x-2 px-3 py-1.5 rounded-sm bg-mc-panel/70 hover:bg-mc-surface border border-mc-border hover:border-mc-border-light text-mc-muted hover:text-mc-text text-xs font-mono transition-all duration-150"
        title="Open Command Palette (Ctrl+K)"
      >
        <Search className="w-3.5 h-3.5 text-mc-muted" />
        <span className="hidden sm:inline">Search SentinelX...</span>
        <kbd className="hidden sm:inline-flex items-center px-1.5 py-0.5 rounded bg-mc-bg border border-mc-border text-[10px] text-mc-muted">
          Ctrl K
        </kbd>
      </button>

      {/* Modal Dialog */}
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4 bg-black/60 backdrop-blur-sm animate-in fade-in duration-150">
          <div className="w-full max-w-2xl rounded-lg bg-mc-panel border border-mc-border shadow-2xl overflow-hidden flex flex-col">
            {/* Search Input Bar */}
            <div className="flex items-center px-4 border-b border-mc-border bg-mc-surface/30">
              <Search className="w-4 h-4 text-mc-accent flex-shrink-0" />
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={handleInputKeyDown}
                placeholder="Search fleet devices, findings, policies, approvals, users..."
                className="w-full px-3 py-3.5 bg-transparent text-mc-text placeholder-mc-muted font-mono text-sm focus:outline-none"
              />
              {loading ? (
                <div className="animate-spin rounded-full h-4 w-4 border-2 border-mc-accent border-t-transparent" />
              ) : (
                <button
                  onClick={() => setIsOpen(false)}
                  className="p-1 text-mc-muted hover:text-mc-text transition-colors"
                >
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>

            {/* Results or Shortcuts Container */}
            <div className="max-h-96 overflow-y-auto p-2">
              {query.trim() === "" ? (
                <div>
                  <div className="px-3 py-1 text-[10px] font-mono uppercase tracking-wider text-mc-muted">
                    Recommended Shortcuts
                  </div>
                  {defaultShortcuts.map((item, idx) => (
                    <button
                      key={idx}
                      onClick={() => handleSelect(item)}
                      className="w-full text-left px-3 py-2.5 rounded-sm hover:bg-mc-surface/70 flex items-center justify-between group transition-colors"
                    >
                      <div className="flex items-center space-x-3">
                        <div className="p-1.5 rounded bg-mc-bg border border-mc-border text-mc-accent">
                          {item.badge === "AI" ? (
                            <Sparkles className="w-4 h-4" />
                          ) : (
                            <Command className="w-4 h-4" />
                          )}
                        </div>
                        <div>
                          <div className="text-xs font-semibold text-mc-text font-mono">
                            {item.title}
                          </div>
                          <div className="text-[11px] text-mc-muted font-sans line-clamp-1">
                            {item.subtitle}
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center space-x-2">
                        <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-mc-bg border border-mc-border text-mc-muted">
                          {item.badge}
                        </span>
                        <ArrowRight className="w-3.5 h-3.5 text-mc-muted group-hover:text-mc-accent transition-colors" />
                      </div>
                    </button>
                  ))}
                </div>
              ) : results.length === 0 && !loading ? (
                <div className="py-12 text-center text-xs font-mono text-mc-muted">
                  No matching devices, policies, approvals or users found for "{query}".
                </div>
              ) : (
                <div>
                  <div className="px-3 py-1 text-[10px] font-mono uppercase tracking-wider text-mc-muted flex items-center justify-between">
                    <span>Search Results ({results.length})</span>
                    <span>Use ↑ ↓ to navigate</span>
                  </div>
                  {results.map((item, idx) => {
                    const isSelected = idx === selectedIndex;
                    return (
                      <button
                        key={idx}
                        onClick={() => handleSelect(item)}
                        className={`w-full text-left px-3 py-2 rounded-sm flex items-center justify-between transition-colors ${
                          isSelected
                            ? "bg-mc-accent/10 border-l-2 border-mc-accent"
                            : "hover:bg-mc-surface/60"
                        }`}
                      >
                        <div className="flex items-center space-x-3 min-w-0">
                          <div className="p-1.5 rounded bg-mc-bg border border-mc-border flex-shrink-0">
                            {getCategoryIcon(item.category)}
                          </div>
                          <div className="min-w-0">
                            <div className="text-xs font-semibold font-mono text-mc-text truncate">
                              {item.title}
                            </div>
                            <div className="text-[11px] text-mc-muted font-sans truncate">
                              {item.subtitle}
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center space-x-2 flex-shrink-0">
                          <span className="text-[9px] font-mono px-1.5 py-0.2 rounded bg-mc-bg border border-mc-border text-mc-muted">
                            {item.badge}
                          </span>
                          <ArrowRight
                            className={`w-3.5 h-3.5 ${
                              isSelected ? "text-mc-accent" : "text-mc-muted"
                            }`}
                          />
                        </div>
                      </button>
                    );
                  })}
                </div>
              )}
            </div>

            {/* Footer */}
            <div className="px-4 py-2 border-t border-mc-border/60 bg-mc-bg/40 flex items-center justify-between text-[11px] font-mono text-mc-muted">
              <span>Press <kbd className="px-1 py-0.5 rounded bg-mc-surface border border-mc-border text-[10px]">Enter</kbd> to select</span>
              <span>Press <kbd className="px-1 py-0.5 rounded bg-mc-surface border border-mc-border text-[10px]">Esc</kbd> to close</span>
            </div>
          </div>
        </div>
      )}
    </>
  );
};
