"use client";

import React, { createContext, useContext, useState, useEffect } from "react";

export interface RoleInfo {
  name: string;
  label: string;
  description: string;
  color: string;
  permissions: string[];
}

export const ROLE_DEFINITIONS: Record<string, RoleInfo> = {
  SUPER_ADMIN: {
    name: "SUPER_ADMIN",
    label: "Super Admin",
    description: "Unrestricted platform & system administration",
    color: "text-purple-400 border-purple-500/30 bg-purple-500/10",
    permissions: ["*"],
  },
  SECURITY_ADMIN: {
    name: "SECURITY_ADMIN",
    label: "Security Administrator",
    description: "Manage policies, approvals, exceptions, integrations & team governance",
    color: "text-mc-accent border-mc-accent/30 bg-mc-accent/10",
    permissions: [
      "organization.read", "users.manage", "roles.read", "devices.read", "devices.manage",
      "policies.read", "policies.manage", "frameworks.read", "schedules.manage",
      "exceptions.read", "exceptions.approve", "approvals.read", "approvals.decide",
      "integrations.manage", "apikeys.manage", "webhooks.manage", "learning.manage",
      "agents.manage", "auditlogs.read", "settings.manage", "findings.remediate"
    ],
  },
  SECURITY_ANALYST: {
    name: "SECURITY_ANALYST",
    label: "Security Analyst",
    description: "Investigate findings, run ad-hoc audits, request exceptions",
    color: "text-cyan-400 border-cyan-500/30 bg-cyan-500/10",
    permissions: [
      "organization.read", "devices.read", "policies.read", "frameworks.read",
      "schedules.read", "exceptions.read", "exceptions.request", "approvals.read",
      "learning.read", "auditlogs.read", "findings.remediate"
    ],
  },
  COMPLIANCE_MANAGER: {
    name: "COMPLIANCE_MANAGER",
    label: "Compliance Manager",
    description: "Review and grant exceptions, framework oversight, audit schedules",
    color: "text-emerald-400 border-emerald-500/30 bg-emerald-500/10",
    permissions: [
      "organization.read", "devices.read", "policies.read", "policies.manage",
      "frameworks.read", "schedules.manage", "exceptions.read", "exceptions.approve",
      "approvals.read", "auditlogs.read"
    ],
  },
  NETWORK_ENGINEER: {
    name: "NETWORK_ENGINEER",
    label: "Network Engineer",
    description: "Device configuration, vendor onboarding, request remediation approvals",
    color: "text-amber-400 border-amber-500/30 bg-amber-500/10",
    permissions: [
      "organization.read", "devices.read", "devices.manage", "policies.read",
      "frameworks.read", "exceptions.request", "approvals.read", "learning.read"
    ],
  },
  AUDITOR: {
    name: "AUDITOR",
    label: "Internal/External Auditor",
    description: "Read-only access to policies, findings, and immutable cryptographic audit trails",
    color: "text-blue-400 border-blue-500/30 bg-blue-500/10",
    permissions: [
      "organization.read", "devices.read", "policies.read", "frameworks.read",
      "schedules.read", "exceptions.read", "approvals.read", "auditlogs.read"
    ],
  },
  APPROVER: {
    name: "APPROVER",
    label: "Change Approver",
    description: "Decide remediation and config push approvals",
    color: "text-rose-400 border-rose-500/30 bg-rose-500/10",
    permissions: [
      "organization.read", "devices.read", "exceptions.read", "approvals.read", "approvals.decide"
    ],
  },
  READ_ONLY: {
    name: "READ_ONLY",
    label: "Read Only",
    description: "Observer access to non-sensitive dashboards",
    color: "text-zinc-400 border-zinc-500/30 bg-zinc-500/10",
    permissions: ["organization.read", "devices.read", "policies.read", "frameworks.read"],
  },
};

interface RoleContextType {
  currentRole: string;
  currentUserId: string;
  roleInfo: RoleInfo;
  setRole: (role: string) => void;
  hasPermission: (permission: string) => boolean;
}

const RoleContext = createContext<RoleContextType | undefined>(undefined);

export const RoleProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [currentRole, setCurrentRoleState] = useState<string>("SECURITY_ADMIN");
  const [currentUserId, setCurrentUserId] = useState<string>("secops-admin@sentinelx.local");

  useEffect(() => {
    const savedRole = localStorage.getItem("snx_role");
    if (savedRole && ROLE_DEFINITIONS[savedRole]) {
      setCurrentRoleState(savedRole);
    }
    const savedUser = localStorage.getItem("snx_user_id");
    if (savedUser) {
      setCurrentUserId(savedUser);
    }
  }, []);

  const setRole = (role: string) => {
    if (!ROLE_DEFINITIONS[role]) return;
    setCurrentRoleState(role);
    localStorage.setItem("snx_role", role);
    const mockEmail = `${role.toLowerCase().replace('_', '-')}-user@sentinelx.local`;
    setCurrentUserId(mockEmail);
    localStorage.setItem("snx_user_id", mockEmail);
  };

  const roleInfo = ROLE_DEFINITIONS[currentRole] || ROLE_DEFINITIONS.SECURITY_ADMIN;

  const hasPermission = (permission: string): boolean => {
    if (roleInfo.permissions.includes("*")) return true;
    return roleInfo.permissions.includes(permission);
  };

  return (
    <RoleContext.Provider value={{ currentRole, currentUserId, roleInfo, setRole, hasPermission }}>
      {children}
    </RoleContext.Provider>
  );
};

export const useRole = (): RoleContextType => {
  const context = useContext(RoleContext);
  if (!context) {
    throw new Error("useRole must be used within a RoleProvider");
  }
  return context;
};
