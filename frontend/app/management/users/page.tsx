"use client";

import React, { useState, useEffect } from "react";
import {
  Users,
  Plus,
  ShieldCheck,
  Check,
  X,
  RefreshCw,
  Lock,
  Mail,
  Building,
  Key,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchUsers, createUser, fetchRoles } from "@/lib/api";
import { useRole, ROLE_DEFINITIONS } from "@/context/RoleContext";

export default function UsersAndRBACPage() {
  const { currentRole, hasPermission } = useRole();
  const [users, setUsers] = useState<any[]>([]);
  const [roles, setRoles] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"users" | "matrix">("users");

  // Add User Modal
  const [showAddModal, setShowAddModal] = useState(false);
  const [newEmail, setNewEmail] = useState("");
  const [newName, setNewName] = useState("");
  const [newRole, setNewRole] = useState("SECURITY_ANALYST");
  const [newDepartment, setNewDepartment] = useState("SecOps");

  const loadData = async () => {
    try {
      setLoading(true);
      const [uData, rData] = await Promise.all([
        fetchUsers(currentRole),
        fetchRoles(currentRole),
      ]);
      setUsers(uData);
      setRoles(rData);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, [currentRole]);

  const handleAddUser = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await createUser(
        {
          email: newEmail,
          full_name: newName,
          role_name: newRole,
          department: newDepartment,
          mfa_enabled: true,
        },
        currentRole
      );
      setShowAddModal(false);
      setNewEmail("");
      setNewName("");
      loadData();
    } catch (err: any) {
      alert(err.message || "Failed to add user");
    }
  };

  const ALL_PERMISSIONS = [
    { key: "organization.read", label: "Organization Telemetry" },
    { key: "users.manage", label: "Manage Enterprise Users" },
    { key: "devices.read", label: "Read Device Configurations" },
    { key: "devices.manage", label: "Onboard / Mutate Devices" },
    { key: "policies.read", label: "Read Compliance Policies" },
    { key: "policies.manage", label: "Author / Update Policies" },
    { key: "schedules.manage", label: "Configure Audit Schedules" },
    { key: "exceptions.request", label: "Request Risk Waivers" },
    { key: "exceptions.approve", label: "Authorize Risk Waivers" },
    { key: "approvals.decide", label: "Authorize CLI Push Gate" },
    { key: "integrations.manage", label: "Configure SIEM / API Keys" },
    { key: "learning.manage", label: "Manage Vendor Learning" },
    { key: "auditlogs.read", label: "Inspect Cryptographic Log" },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Enterprise Users & RBAC Matrix"
        description="Principle of least privilege enterprise access governance. Define roles, configure multi-factor enforcement, and inspect granular system entitlements."
        badge="Zero-Trust Access"
        actions={
          <div className="flex items-center space-x-2">
            <button
              onClick={loadData}
              className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
            {hasPermission("users.manage") && (
              <button
                onClick={() => setShowAddModal(true)}
                className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-accent hover:bg-mc-accent-bright text-white text-xs font-mono font-semibold transition-all shadow-sm"
              >
                <Plus className="w-3.5 h-3.5" />
                <span>Invite User</span>
              </button>
            )}
          </div>
        }
      />

      {/* ── Tabs Header ─────────────────────────────────────────────── */}
      <div className="flex items-center space-x-2 border-b border-mc-border pb-1">
        <button
          onClick={() => setActiveTab("users")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "users"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <Users className="w-4 h-4" />
          <span>Active Team Members ({users.length})</span>
        </button>
        <button
          onClick={() => setActiveTab("matrix")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "matrix"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <ShieldCheck className="w-4 h-4" />
          <span>Granular Entitlements Matrix</span>
        </button>
      </div>

      {/* ── Tab 1: Users Table ──────────────────────────────────────── */}
      {activeTab === "users" && (
        <div className="rounded-md bg-mc-panel border border-mc-border shadow-md overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-mc-bg/70 text-mc-muted uppercase tracking-wider border-b border-mc-border">
                <tr>
                  <th className="px-4 py-3">User / Identity</th>
                  <th className="px-4 py-3">Assigned Role</th>
                  <th className="px-4 py-3">Department</th>
                  <th className="px-4 py-3">MFA Status</th>
                  <th className="px-4 py-3">Account Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-mc-border/40">
                {users.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-4 py-12 text-center text-mc-muted">
                      {loading ? "Loading users..." : "No users found."}
                    </td>
                  </tr>
                ) : (
                  users.map((u) => {
                    const roleMeta = ROLE_DEFINITIONS[u.role_name] || { label: u.role_name, color: "text-mc-muted" };
                    return (
                      <tr key={u.id} className="hover:bg-mc-surface/50 transition-colors">
                        <td className="px-4 py-3">
                          <div className="flex items-center space-x-2.5">
                            <div className="w-7 h-7 rounded-full bg-mc-bg border border-mc-border flex items-center justify-center text-mc-accent font-bold">
                              {(u.full_name || u.email).substring(0, 2).toUpperCase()}
                            </div>
                            <div>
                              <div className="font-semibold text-mc-text">{u.full_name || "Enterprise User"}</div>
                              <div className="text-[10px] text-mc-muted">{u.email}</div>
                            </div>
                          </div>
                        </td>
                        <td className="px-4 py-3">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-mono border ${roleMeta.color}`}>
                            {roleMeta.label}
                          </span>
                        </td>
                        <td className="px-4 py-3 text-mc-muted">{u.department || "Network Security"}</td>
                        <td className="px-4 py-3">
                          {u.mfa_enabled ? (
                            <span className="inline-flex items-center space-x-1 text-emerald-400 text-[11px]">
                              <ShieldCheck className="w-3.5 h-3.5" />
                              <span>Enforced</span>
                            </span>
                          ) : (
                            <span className="text-amber-400 text-[11px]">Disabled</span>
                          )}
                        </td>
                        <td className="px-4 py-3">
                          <StatusBadge status={u.is_active ? "ACTIVE" : "INACTIVE"} size="sm" />
                        </td>
                        <td className="px-4 py-3 text-right">
                          <button
                            disabled={!hasPermission("users.manage")}
                            className="px-2.5 py-1 rounded bg-mc-bg border border-mc-border hover:border-mc-accent text-mc-muted hover:text-mc-accent text-[11px] transition-colors disabled:opacity-40"
                          >
                            Edit
                          </button>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ── Tab 2: Entitlements Matrix ──────────────────────────────── */}
      {activeTab === "matrix" && (
        <div className="rounded-md bg-mc-panel border border-mc-border shadow-md overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs font-mono">
              <thead className="bg-mc-bg/70 text-mc-muted uppercase tracking-wider border-b border-mc-border">
                <tr>
                  <th className="px-4 py-3 sticky left-0 bg-mc-bg">Permission Key</th>
                  {Object.keys(ROLE_DEFINITIONS).map((rKey) => (
                    <th key={rKey} className="px-3 py-3 text-center">
                      <span className="block text-[10px]">{rKey}</span>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-mc-border/40">
                {ALL_PERMISSIONS.map(({ key, label }) => (
                  <tr key={key} className="hover:bg-mc-surface/40">
                    <td className="px-4 py-2.5 sticky left-0 bg-mc-panel/90 font-semibold text-mc-text">
                      <div>{label}</div>
                      <span className="text-[9px] text-mc-muted">{key}</span>
                    </td>
                    {Object.entries(ROLE_DEFINITIONS).map(([rKey, def]) => {
                      const granted = def.permissions.includes("*") || def.permissions.includes(key);
                      return (
                        <td key={rKey} className="px-3 py-2.5 text-center">
                          {granted ? (
                            <Check className="w-4 h-4 text-emerald-400 mx-auto" />
                          ) : (
                            <span className="text-zinc-700 block">-</span>
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* ── Modal: Invite User ──────────────────────────────────────── */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div className="w-full max-w-md rounded-lg bg-mc-panel border border-mc-border shadow-2xl p-6 space-y-4 font-mono text-xs">
            <div className="flex items-center justify-between border-b border-mc-border pb-3">
              <span className="font-bold text-sm text-mc-text uppercase">Invite Enterprise User</span>
              <button onClick={() => setShowAddModal(false)} className="text-mc-muted hover:text-mc-text">
                ✕
              </button>
            </div>

            <form onSubmit={handleAddUser} className="space-y-3">
              <div>
                <label className="block text-mc-muted text-[10px] mb-1">EMAIL ADDRESS</label>
                <input
                  type="email"
                  required
                  value={newEmail}
                  onChange={(e) => setNewEmail(e.target.value)}
                  placeholder="analyst@enterprise.com"
                  className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>
              <div>
                <label className="block text-mc-muted text-[10px] mb-1">FULL NAME</label>
                <input
                  type="text"
                  required
                  value={newName}
                  onChange={(e) => setNewName(e.target.value)}
                  placeholder="Dr. Rajesh Sharma"
                  className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">RBAC ROLE</label>
                  <select
                    value={newRole}
                    onChange={(e) => setNewRole(e.target.value)}
                    className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  >
                    {Object.keys(ROLE_DEFINITIONS).map((r) => (
                      <option key={r} value={r}>{r}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-mc-muted text-[10px] mb-1">DEPARTMENT</label>
                  <input
                    type="text"
                    value={newDepartment}
                    onChange={(e) => setNewDepartment(e.target.value)}
                    className="w-full px-2.5 py-1.5 rounded bg-mc-bg border border-mc-border text-mc-text focus:outline-none focus:border-mc-accent"
                  />
                </div>
              </div>
              <div className="flex justify-end space-x-2 pt-3 border-t border-mc-border">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-3 py-1.5 rounded bg-mc-surface text-mc-muted hover:text-mc-text"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded bg-mc-accent hover:bg-mc-accent-bright text-white font-semibold"
                >
                  Create User
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
