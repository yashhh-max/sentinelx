"use client";

import React, { useState, useEffect } from "react";
import {
  Share2,
  Key,
  Webhook,
  Activity,
  CheckCircle2,
  XCircle,
  RefreshCw,
  Play,
  Plus,
  Copy,
  ExternalLink,
} from "lucide-react";
import { PageHeader } from "@/components/management/PageHeader";
import { StatusBadge } from "@/components/management/StatusBadge";
import { fetchIntegrations, testIntegrationConnection } from "@/lib/api";
import { useRole } from "@/context/RoleContext";

export default function IntegrationsPage() {
  const { currentRole, hasPermission } = useRole();
  const [integrations, setIntegrations] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"integrations" | "apikeys">("integrations");
  const [testResults, setTestResults] = useState<{ [id: string]: any }>({});
  const [testingId, setTestingId] = useState<string | null>(null);

  const loadIntegrations = async () => {
    try {
      setLoading(true);
      const data = await fetchIntegrations(currentRole);
      setIntegrations(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadIntegrations();
  }, [currentRole]);

  const handleTestConnection = async (id: string) => {
    try {
      setTestingId(id);
      const res = await testIntegrationConnection(id, currentRole);
      setTestResults((prev) => ({ ...prev, [id]: res }));
    } catch (e: any) {
      setTestResults((prev) => ({
        ...prev,
        [id]: { status: "FAILED", message: e.message || "Ping error" },
      }));
    } finally {
      setTestingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="SIEM, SOAR & API Integrations"
        description="Stream real-time audit findings, alerts, and baseline mutations into enterprise security data lakes, automated ticketing, and incident response orchestrators."
        badge="Enterprise Connectors"
        actions={
          <button
            onClick={loadIntegrations}
            className="p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border text-mc-muted hover:text-mc-text transition-colors"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
          </button>
        }
      />

      {/* ── Tabs ───────────────────────────────────────────────────── */}
      <div className="flex items-center space-x-2 border-b border-mc-border pb-1">
        <button
          onClick={() => setActiveTab("integrations")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "integrations"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <Share2 className="w-4 h-4" />
          <span>Connected SIEM & SOAR ({integrations.length})</span>
        </button>
        <button
          onClick={() => setActiveTab("apikeys")}
          className={`flex items-center space-x-2 px-4 py-2 text-xs font-mono font-semibold transition-colors ${
            activeTab === "apikeys"
              ? "text-mc-accent border-b-2 border-mc-accent"
              : "text-mc-muted hover:text-mc-text"
          }`}
        >
          <Key className="w-4 h-4" />
          <span>API Keys & Ingestion Webhooks</span>
        </button>
      </div>

      {/* ── Tab 1: Connected Integrations ─────────────────────────── */}
      {activeTab === "integrations" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {integrations.length === 0 ? (
            <div className="col-span-2 p-12 text-center text-xs font-mono text-mc-muted rounded-md bg-mc-panel border border-mc-border">
              {loading ? "Loading integrations..." : "No integrations configured."}
            </div>
          ) : (
            integrations.map((integ) => {
              const test = testResults[integ.id];
              return (
                <div
                  key={integ.id}
                  className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md space-y-4 font-mono text-xs flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2.5">
                        <div className="p-2 rounded bg-mc-bg border border-mc-border text-mc-accent">
                          <Share2 className="w-4 h-4" />
                        </div>
                        <div>
                          <div className="font-bold text-sm text-mc-text">{integ.name}</div>
                          <span className="text-[10px] text-mc-muted uppercase">{integ.integration_type}</span>
                        </div>
                      </div>
                      <StatusBadge status={integ.status} size="sm" />
                    </div>

                    <p className="text-[11px] text-mc-muted font-sans mt-3">
                      {integ.description || "Forwarding telemetry events, findings, and drift alerts to enterprise pipelines."}
                    </p>

                    <div className="mt-4 p-3 rounded bg-mc-bg border border-mc-border space-y-1.5 text-[11px]">
                      <div className="flex items-center justify-between text-mc-muted">
                        <span>Target Endpoint:</span>
                        <span className="text-mc-text truncate max-w-xs">{integ.endpoint_url || "https://splunk.corp.net:8088/services/collector"}</span>
                      </div>
                      <div className="flex items-center justify-between text-mc-muted">
                        <span>Events Forwarded:</span>
                        <span className="text-mc-text font-bold">{integ.events_forwarded || 1284}</span>
                      </div>
                      <div className="flex items-center justify-between text-mc-muted">
                        <span>Last Dispatch:</span>
                        <span className="text-mc-text">{integ.last_sync || "2 mins ago"}</span>
                      </div>
                    </div>

                    {/* Test result feedback banner */}
                    {test && (
                      <div
                        className={`mt-3 p-2.5 rounded border text-[11px] flex items-center justify-between ${
                          test.status === "CONNECTED"
                            ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                            : "bg-red-500/10 border-red-500/30 text-red-400"
                        }`}
                      >
                        <div className="flex items-center space-x-2">
                          {test.status === "CONNECTED" ? (
                            <CheckCircle2 className="w-4 h-4" />
                          ) : (
                            <XCircle className="w-4 h-4" />
                          )}
                          <span>{test.message || "Connection active and verified"}</span>
                        </div>
                        <span className="text-[10px]">{test.latency_ms || 24} ms</span>
                      </div>
                    )}
                  </div>

                  <div className="pt-3 border-t border-mc-border/60 flex items-center justify-between">
                    <span className="text-[10px] text-mc-muted">Authentication: Encrypted Secret</span>
                    <button
                      onClick={() => handleTestConnection(integ.id)}
                      disabled={testingId === integ.id || !hasPermission("integrations.manage")}
                      className="flex items-center space-x-1 px-3 py-1 rounded bg-mc-bg border border-mc-border hover:border-mc-accent text-mc-muted hover:text-mc-accent transition-colors text-[11px] disabled:opacity-40"
                    >
                      <Activity className={`w-3.5 h-3.5 ${testingId === integ.id ? "animate-spin" : ""}`} />
                      <span>{testingId === integ.id ? "Testing..." : "Test Connection"}</span>
                    </button>
                  </div>
                </div>
              );
            })
          )}
        </div>
      )}

      {/* ── Tab 2: API Keys & Webhooks ─────────────────────────────── */}
      {activeTab === "apikeys" && (
        <div className="space-y-6">
          <div className="p-5 rounded-md bg-mc-panel border border-mc-border shadow-md space-y-4 font-mono text-xs">
            <div className="flex items-center justify-between">
              <div>
                <h4 className="font-bold text-sm text-mc-text uppercase">Active Ingestion API Keys</h4>
                <p className="text-[11px] text-mc-muted font-sans mt-0.5">
                  Machine-to-machine authentication keys for automated CI/CD network policy validation.
                </p>
              </div>
              {hasPermission("apikeys.manage") && (
                <button
                  onClick={() => alert("Mock API key generated: snx_live_948f20b8e7c1092a")}
                  className="flex items-center space-x-1.5 px-3 py-1.5 rounded bg-mc-accent hover:bg-mc-accent-bright text-white font-semibold transition-colors"
                >
                  <Plus className="w-3.5 h-3.5" />
                  <span>Generate Key</span>
                </button>
              )}
            </div>

            <div className="space-y-2">
              {[
                { name: "GitLab CI/CD Pipeline Key", prefix: "snx_live_94f8...", created: "14 days ago", role: "NETWORK_ENGINEER", status: "ACTIVE" },
                { name: "Arista eAPI Poller", prefix: "snx_live_33b2...", created: "32 days ago", role: "SECURITY_ADMIN", status: "ACTIVE" },
                { name: "SIEM Forwarder Demon", prefix: "snx_live_a819...", created: "60 days ago", role: "AUDITOR", status: "ACTIVE" },
              ].map((k, i) => (
                <div key={i} className="p-3 rounded bg-mc-bg border border-mc-border flex items-center justify-between">
                  <div>
                    <div className="font-semibold text-mc-text">{k.name}</div>
                    <div className="text-[10px] text-mc-muted mt-0.5">{k.prefix} • Scope: {k.role}</div>
                  </div>
                  <div className="flex items-center space-x-3">
                    <StatusBadge status={k.status} size="sm" />
                    <button
                      onClick={() => alert(`Copied key prefix: ${k.prefix}`)}
                      className="p-1 text-mc-muted hover:text-mc-text"
                      title="Copy Key Prefix"
                    >
                      <Copy className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
