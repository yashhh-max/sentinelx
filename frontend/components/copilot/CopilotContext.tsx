"use client";

import React, { createContext, useContext, useState, useEffect } from "react";
import { fetchCopilotStatus, CopilotStatus } from "@/lib/api";

export interface ScopedContext {
  audit_id?: string;
  finding_id?: string;
  device_id?: string;
  vendor?: string;
}

interface CopilotContextType {
  isOpen: boolean;
  openCopilot: (context?: ScopedContext, initialPrompt?: string) => void;
  closeCopilot: () => void;
  toggleCopilot: () => void;
  activeContext: ScopedContext | null;
  setScopedContext: (context: ScopedContext | null) => void;
  clearScopedContext: () => void;
  pendingPrompt: string | null;
  clearPendingPrompt: () => void;
  userRole: string;
  setUserRole: (role: string) => void;
  status: CopilotStatus | null;
}

const CopilotContext = createContext<CopilotContextType | undefined>(undefined);

export function CopilotProvider({ children }: { children: React.ReactNode }) {
  const [isOpen, setIsOpen] = useState(false);
  const [activeContext, setActiveContext] = useState<ScopedContext | null>(null);
  const [pendingPrompt, setPendingPrompt] = useState<string | null>(null);
  const [userRole, setUserRole] = useState<string>("SECURITY_ADMIN");
  const [status, setStatus] = useState<CopilotStatus | null>(null);

  useEffect(() => {
    fetchCopilotStatus()
      .then(setStatus)
      .catch(() => null);
  }, []);

  const openCopilot = (context?: ScopedContext, initialPrompt?: string) => {
    if (context) setActiveContext(context);
    if (initialPrompt) setPendingPrompt(initialPrompt);
    setIsOpen(true);
  };

  const closeCopilot = () => setIsOpen(false);
  const toggleCopilot = () => setIsOpen((prev) => !prev);
  const clearScopedContext = () => setActiveContext(null);
  const clearPendingPrompt = () => setPendingPrompt(null);

  return (
    <CopilotContext.Provider
      value={{
        isOpen,
        openCopilot,
        closeCopilot,
        toggleCopilot,
        activeContext,
        setScopedContext: setActiveContext,
        clearScopedContext,
        pendingPrompt,
        clearPendingPrompt,
        userRole,
        setUserRole,
        status,
      }}
    >
      {children}
    </CopilotContext.Provider>
  );
}

export function useCopilot() {
  const context = useContext(CopilotContext);
  if (!context) {
    throw new Error("useCopilot must be used within a CopilotProvider");
  }
  return context;
}
