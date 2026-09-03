"use client";

import React, { useState, useRef, useEffect } from "react";
import { useRole, ROLE_DEFINITIONS } from "@/context/RoleContext";
import { Shield, ChevronDown, Check, UserCheck, Lock } from "lucide-react";

export const RoleSimulator: React.FC = () => {
  const { currentRole, setRole, roleInfo } = useRole();
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <div className="relative inline-block text-left" ref={dropdownRef}>
      {/* Trigger Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 px-2.5 py-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border hover:border-mc-border-light text-xs font-mono transition-all duration-150 shadow-sm"
        title="Simulate enterprise RBAC role"
      >
        <Shield className="w-3.5 h-3.5 text-mc-accent" />
        <span className="text-mc-muted hidden md:inline">Role:</span>
        <span className="font-semibold text-mc-text">{roleInfo.label}</span>
        <ChevronDown className="w-3 h-3 text-mc-muted" />
      </button>

      {/* Dropdown Menu */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-72 rounded-md bg-mc-panel border border-mc-border shadow-2xl z-50 py-1.5 backdrop-blur-md">
          <div className="px-3 py-2 border-b border-mc-border/60">
            <div className="flex items-center space-x-1.5 text-xs font-semibold text-mc-text">
              <UserCheck className="w-3.5 h-3.5 text-mc-accent" />
              <span>RBAC Role Simulator</span>
            </div>
            <p className="text-[10px] text-mc-muted mt-0.5 font-mono">
              Switch roles to test server-side permission gates in real time.
            </p>
          </div>

          <div className="max-h-80 overflow-y-auto py-1">
            {Object.entries(ROLE_DEFINITIONS).map(([key, def]) => {
              const isSelected = key === currentRole;
              return (
                <button
                  key={key}
                  onClick={() => {
                    setRole(key);
                    setIsOpen(false);
                  }}
                  className={`w-full text-left px-3 py-2 text-xs flex items-start space-x-2.5 transition-colors ${
                    isSelected
                      ? "bg-mc-accent/10 text-mc-accent"
                      : "text-mc-text hover:bg-mc-surface/70"
                  }`}
                >
                  <div className="mt-0.5 flex-shrink-0">
                    {isSelected ? (
                      <Check className="w-3.5 h-3.5 text-mc-accent" />
                    ) : (
                      <Lock className="w-3.5 h-3.5 text-mc-muted/60" />
                    )}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold font-mono">{def.label}</span>
                      <span className={`text-[9px] px-1.5 py-0.2 rounded font-mono border ${def.color}`}>
                        {key}
                      </span>
                    </div>
                    <p className="text-[10px] text-mc-muted font-sans mt-0.5 line-clamp-1">
                      {def.description}
                    </p>
                  </div>
                </button>
              );
            })}
          </div>

          <div className="px-3 py-2 bg-mc-bg/50 border-t border-mc-border/60 text-[10px] text-mc-muted font-mono flex items-center justify-between">
            <span>Enforced via X-User-Role</span>
            <span className="text-mc-pass-fg font-semibold">Active</span>
          </div>
        </div>
      )}
    </div>
  );
};
