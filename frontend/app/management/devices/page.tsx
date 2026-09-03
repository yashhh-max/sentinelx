"use client";

import React, { useState, useEffect } from "react";
import {
  Server,
  Filter,
  Search,
  RefreshCw,
  AlertTriangle,
  Bot,
  ExternalLink,
  ShieldCheck,
  Building,
  MapPin,
  User,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchManagementDevices } from "@/lib/api";
import { useRole } from "@/context/RoleContext";
import { useCopilot } from "@/components/copilot";

export default function FleetDevicesPage() {
  const { currentRole } = useRole();
  const { openCopilot } = useCopilot();
  const [devices, setDevices] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [vendorFilter, setVendorFilter] = useState("ALL");
  const [statusFilter, setStatusFilter] = useState("ALL");
  const [selectedDevice, setSelectedDevice] = useState<any>(null);

  const loadDevices = async () => {
    try {
      setLoading(true);
      const data = await fetchManagementDevices(currentRole);
      setDevices(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDevices();
  }, [currentRole]);

  const filtered = devices.filter((d) => {
    const matchesSearch =
      d.id.toLowerCase().includes(search.toLowerCase()) ||
      d.hostname.toLowerCase().includes(search.toLowerCase()) ||
      (d.ip_address && d.ip_address.includes(search));
    const matchesVendor = vendorFilter === "ALL" || d.vendor.toLowerCase() === vendorFilter.toLowerCase();
    const matchesStatus = statusFilter === "ALL" || d.status.toUpperCase() === statusFilter.toUpperCase();
    return matchesSearch && matchesVendor && matchesStatus;
  });

  return (
    <div className="space-y-6">
      <PageHeader
        title="Fleet & Device Inventory"
        description="Continuous visibility across multi-vendor routing and switching infrastructure. Real-time configuration drift detection and compliance posture tracking."
        badge="Enterprise Fleet"
        actions={
          <div className="flex items-center space-x-2">
            <button
              onClick={loadDevices}
              className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
              title="Refresh Fleet Devices"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
            </button>
            <button
              onClick={() => openCopilot()}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-accent/50 text-mc-accent text-xs font-mono font-medium"
            >
              <Bot className="w-3.5 h-3.5" />
              <span>Ask Copilot About Fleet</span>
            </button>
          </div>
        }
      />

      {/* ── Filter Bar ─────────────────────────────────────────────── */}
      <div className="p-4 rounded-md bg-mc-panel border border-mc-border flex flex-col md:flex-row md:items-center justify-between gap-3">
        {/* Search */}
        <div className="relative flex-1 max-w-md">
          <Search className="w-4 h-4 text-mc-muted absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by hostname, device ID, or IP..."
            className="w-full pl-9 pr-3 py-1.5 rounded-sm bg-mc-bg border border-mc-border text-xs font-mono text-mc-text placeholder-mc-muted focus:outline-none focus:border-mc-accent"
          />
        </div>

        {/* Dropdown Filters */}
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-1.5 text-xs font-mono text-mc-muted">
            <Filter className="w-3.5 h-3.5" />
            <span>Vendor:</span>
            <select
              value={vendorFilter}
              onChange={(e) => setVendorFilter(e.target.value)}
              className="px-2 py-1 rounded bg-mc-bg border border-mc-border text-mc-text text-xs font-mono focus:outline-none focus:border-mc-accent"
            >
              <option value="ALL">All Vendors</option>
              <option value="cisco">Cisco Systems</option>
              <option value="juniper">Juniper Networks</option>
              <option value="vendorx">VendorX Cloud</option>
            </select>
          </div>

          <div className="flex items-center space-x-1.5 text-xs font-mono text-mc-muted">
            <span>Status:</span>
            <select
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
              className="px-2 py-1 rounded bg-mc-bg border border-mc-border text-mc-text text-xs font-mono focus:outline-none focus:border-mc-accent"
            >
              <option value="ALL">All Statuses</option>
              <option value="COMPLIANT">Compliant</option>
              <option value="NON_COMPLIANT">Non-Compliant</option>
              <option value="DRIFTED">Drifted</option>
            </select>
          </div>
        </div>
      </div>

      {/* ── Devices Table ───────────────────────────────────────────── */}
      <div className="rounded-md bg-mc-panel border border-mc-border shadow-md overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-mc-bg/70 text-mc-muted uppercase tracking-wider border-b border-mc-border">
              <tr>
                <th className="px-4 py-3">Device / Hostname</th>
                <th className="px-4 py-3">Vendor / OS</th>
                <th className="px-4 py-3">IP Address</th>
                <th className="px-4 py-3">Location & BU</th>
                <th className="px-4 py-3">Criticality</th>
                <th className="px-4 py-3">Score</th>
                <th className="px-4 py-3">Compliance</th>
                <th className="px-4 py-3">Drift Status</th>
                <th className="px-4 py-3 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-mc-border/40">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-4 py-12 text-center text-mc-muted">
                    {loading ? "Loading fleet devices..." : "No devices match filter criteria."}
                  </td>
                </tr>
              ) : (
                filtered.map((dev) => (
                  <tr
                    key={dev.id}
                    className="hover:bg-mc-surface/50 transition-colors cursor-pointer group"
                    onClick={() => setSelectedDevice(dev)}
                  >
                    <td className="px-4 py-3">
                      <div className="flex items-center space-x-2.5">
                        <Server className="w-4 h-4 text-mc-accent flex-shrink-0" />
                        <div>
                          <div className="font-semibold text-mc-text">{dev.id}</div>
                          <div className="text-[10px] text-mc-muted">{dev.hostname}</div>
                        </div>
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="text-mc-text uppercase">{dev.vendor}</div>
                      <div className="text-[10px] text-mc-muted">{dev.os_version}</div>
                    </td>
                    <td className="px-4 py-3 text-mc-muted">{dev.ip_address || "10.0.0.1"}</td>
                    <td className="px-4 py-3">
                      <div className="text-mc-text">{dev.site}</div>
                      <div className="text-[10px] text-mc-muted">{dev.business_unit}</div>
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={`px-1.5 py-0.5 rounded text-[10px] border ${
                          dev.criticality === "CRITICAL"
                            ? "bg-red-500/10 text-red-400 border-red-500/30"
                            : dev.criticality === "HIGH"
                            ? "bg-rose-500/10 text-rose-400 border-rose-500/30"
                            : "bg-amber-500/10 text-amber-400 border-amber-500/30"
                        }`}
                      >
                        {dev.criticality}
                      </span>
                    </td>
                    <td className="px-4 py-3 font-bold text-mc-text">
                      {dev.compliance_score?.toFixed(1)}%
                    </td>
                    <td className="px-4 py-3">
                      <StatusBadge status={dev.status} size="sm" />
                    </td>
                    <td className="px-4 py-3">
                      {dev.drift_detected ? (
                        <span className="inline-flex items-center space-x-1 text-amber-400 font-semibold text-[11px]">
                          <AlertTriangle className="w-3 h-3" />
                          <span>Drift Detected</span>
                        </span>
                      ) : (
                        <span className="text-emerald-400 text-[11px]">Baseline Match</span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          setSelectedDevice(dev);
                        }}
                        className="px-2.5 py-1 rounded bg-mc-bg border border-mc-border hover:border-mc-accent text-mc-muted hover:text-mc-accent text-[11px] transition-colors"
                      >
                        Inspect
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* ── Device Detail Drawer / Modal ────────────────────────────── */}
      {selectedDevice && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/60 backdrop-blur-sm animate-in fade-in">
          <div className="w-full max-w-2xl rounded-lg bg-mc-panel border border-mc-border shadow-2xl overflow-hidden flex flex-col">
            <div className="p-5 border-b border-mc-border flex items-center justify-between bg-mc-surface/30">
              <div className="flex items-center space-x-3">
                <div className="p-2 rounded bg-mc-bg border border-mc-border text-mc-accent">
                  <Server className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="text-base font-bold font-mono text-mc-text">{selectedDevice.id}</h3>
                  <p className="text-xs text-mc-muted">{selectedDevice.hostname}</p>
                </div>
              </div>
              <button
                onClick={() => setSelectedDevice(null)}
                className="text-mc-muted hover:text-mc-text font-mono text-sm px-2 py-1"
              >
                ✕
              </button>
            </div>

            <div className="p-6 space-y-4 max-h-[70vh] overflow-y-auto font-mono text-xs">
              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                <div className="p-3 rounded bg-mc-bg border border-mc-border">
                  <div className="text-mc-muted text-[10px]">VENDOR / MODEL</div>
                  <div className="font-semibold text-mc-text uppercase mt-0.5">{selectedDevice.vendor}</div>
                  <div className="text-[10px] text-mc-muted">{selectedDevice.model}</div>
                </div>
                <div className="p-3 rounded bg-mc-bg border border-mc-border">
                  <div className="text-mc-muted text-[10px]">MANAGEMENT IP</div>
                  <div className="font-semibold text-mc-text mt-0.5">{selectedDevice.ip_address}</div>
                </div>
                <div className="p-3 rounded bg-mc-bg border border-mc-border">
                  <div className="text-mc-muted text-[10px]">COMPLIANCE POSTURE</div>
                  <div className="font-semibold text-mc-text mt-0.5">{selectedDevice.compliance_score}%</div>
                </div>
              </div>

              {/* Drift & Configuration Status */}
              <div className="p-4 rounded bg-mc-bg border border-mc-border space-y-2">
                <div className="text-xs font-semibold text-mc-text flex items-center space-x-2">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  <span>Configuration Drift & Baseline Integrity</span>
                </div>
                <p className="text-[11px] text-mc-muted font-sans">
                  {selectedDevice.drift_detected
                    ? `Drift detected: ${selectedDevice.last_drift}. Hash chain verification indicates out-of-band edit.`
                    : "No drift detected. Running running-config SHA-256 matches verified golden baseline."}
                </p>
              </div>

              {/* Ownership & Location */}
              <div className="space-y-1.5 py-2 border-y border-mc-border/60">
                <div className="flex items-center justify-between text-mc-muted">
                  <span className="flex items-center space-x-1.5"><MapPin className="w-3.5 h-3.5" /><span>Site:</span></span>
                  <span className="text-mc-text">{selectedDevice.site}</span>
                </div>
                <div className="flex items-center justify-between text-mc-muted">
                  <span className="flex items-center space-x-1.5"><Building className="w-3.5 h-3.5" /><span>Business Unit:</span></span>
                  <span className="text-mc-text">{selectedDevice.business_unit}</span>
                </div>
                <div className="flex items-center justify-between text-mc-muted">
                  <span className="flex items-center space-x-1.5"><User className="w-3.5 h-3.5" /><span>SecOps Owner:</span></span>
                  <span className="text-mc-text">{selectedDevice.owner}</span>
                </div>
              </div>
            </div>

            <div className="p-4 border-t border-mc-border bg-mc-bg/40 flex items-center justify-between">
              <button
                onClick={() => {
                  setSelectedDevice(null);
                  openCopilot();
                }}
                className="flex items-center space-x-1.5 text-mc-accent text-xs font-mono hover:underline"
              >
                <Bot className="w-3.5 h-3.5" />
                <span>Ask Copilot: "Audit {selectedDevice.id}"</span>
              </button>
              <button
                onClick={() => setSelectedDevice(null)}
                className="px-4 py-1.5 rounded-sm bg-mc-surface hover:bg-mc-border text-mc-text text-xs font-mono transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
