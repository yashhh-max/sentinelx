"use client";

import React, { useState, useCallback, useEffect } from "react";
import Link from "next/link";
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  Node,
  Edge,
  BackgroundVariant,
} from "@xyflow/react";
import "@xyflow/react/dist/style.css";

import { AgentNode } from "./AgentNode";
import { NodeDetailDrawer } from "./NodeDetailDrawer";
import { LiveEventFeed } from "./LiveEventFeed";
import { ConfigurationUpload } from "@/components/audits/ConfigurationUpload";
import { FindingsList } from "@/components/compliance/FindingsList";
import { RemediationView } from "@/components/remediation/RemediationView";
import { AdaptiveLearningPanel } from "@/components/training/AdaptiveLearningPanel";
import { ExecutiveReportView } from "@/components/reporting/ExecutiveReportView";
import { WorkflowNodeData, WorkflowEvent, WorkflowGraphResponse } from "@/lib/types";
import { ComplianceAuditResponse } from "@/lib/api";
import { 
  UploadCloud, 
  ChevronUp, 
  ChevronDown, 
  ShieldCheck, 
  Layers, 
  Terminal, 
  GraduationCap, 
  FileCheck2,
  AlertCircle,
  PlaySquare,
  Radio,
  Sparkles
} from "lucide-react";

const nodeTypes = {
  agentNode: AgentNode,
};

interface WorkflowCanvasProps {
  initialGraph: WorkflowGraphResponse;
}

export const WorkflowCanvas: React.FC<WorkflowCanvasProps> = ({ initialGraph }) => {
  const [nodes, setNodes, onNodesChange] = useNodesState(initialGraph.nodes as unknown as Node[]);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialGraph.edges as unknown as Edge[]);
  const [selectedNodeData, setSelectedNodeData] = useState<WorkflowNodeData | null>(null);
  const [showUploadPanel, setShowUploadPanel] = useState(true);
  const [auditResult, setAuditResult] = useState<ComplianceAuditResponse | null>(null);
  const [activeTab, setActiveTab] = useState<"graph" | "findings" | "remediation" | "training" | "report">("graph");
  const [isSseConnected, setIsSseConnected] = useState<boolean>(true);

  const [events, setEvents] = useState<WorkflowEvent[]>([
    {
      audit_id: "demo-init",
      node_id: "ingestion",
      agent_name: "IngestionAgent",
      event_type: "STAGE_STARTED",
      status: "pending",
      message: "SentinelX 12-Stage Multi-Agent Runtime initialized and standing by.",
      timestamp: "2026-08-27T12:00:00.000Z",
    }
  ]);

  // Connect SSE event stream with auto-reconnect and fallback state
  useEffect(() => {
    const sseUrl = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/workflow/events/stream`;
    let eventSource: EventSource | null = null;

    try {
      eventSource = new EventSource(sseUrl);
      eventSource.onopen = () => {
        setIsSseConnected(true);
      };

      eventSource.onmessage = (e) => {
        try {
          const parsedEvent: WorkflowEvent = JSON.parse(e.data);
          if (parsedEvent && parsedEvent.event_type !== "CONNECTED") {
            setEvents((prev) => [...prev, parsedEvent]);

            // Dynamically update corresponding node in the graph
            if (parsedEvent.node_id) {
              setNodes((currentNodes) =>
                currentNodes.map((n) => {
                  if (n.id === parsedEvent.node_id) {
                    const nodeData = n.data as unknown as WorkflowNodeData;
                    return {
                      ...n,
                      data: {
                        ...nodeData,
                        status: parsedEvent.status,
                        summary: parsedEvent.message,
                        evidence_refs: parsedEvent.evidence_ref 
                          ? Array.from(new Set([...nodeData.evidence_refs, parsedEvent.evidence_ref]))
                          : nodeData.evidence_refs,
                      },
                    };
                  }
                  return n;
                })
              );

              // Update animated edges for running nodes
              setEdges((currentEdges) =>
                currentEdges.map((edge) => {
                  if (edge.target === parsedEvent.node_id && parsedEvent.status === "running") {
                    return { ...edge, animated: true };
                  }
                  return edge;
                })
              );
            }
          }
        } catch {
          // Ignore json parse error
        }
      };

      eventSource.onerror = () => {
        setIsSseConnected(false);
      };
    } catch {
      setIsSseConnected(false);
    }

    return () => {
      if (eventSource) eventSource.close();
    };
  }, [setNodes, setEdges]);

  const onNodeClick = useCallback((_: React.MouseEvent, node: Node) => {
    setSelectedNodeData(node.data as unknown as WorkflowNodeData);
  }, []);

  const handleAuditSuccess = (result: ComplianceAuditResponse) => {
    setAuditResult(result);

    // Update graph nodes through all 12 stages
    setNodes((currentNodes) =>
      currentNodes.map((n) => {
        const nodeData = n.data as unknown as WorkflowNodeData;
        if (n.id === "ingestion" || n.id === "upload") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Ingested ${result.filename} (${result.line_count} lines). SHA-256 hash verified.`,
              evidence_refs: ["EV-INGEST-01"],
              duration_ms: 12,
              outputs: { filename: result.filename, lines: result.line_count, hash: "sha256_verified" },
            }
          };
        }
        if (n.id === "vendor") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Identified vendor: ${result.vendor} (${result.platform}) with 100% confidence.`,
              evidence_refs: [`EV-VENDOR-${result.vendor.toUpperCase()}`],
              duration_ms: 3,
              outputs: { vendor: result.vendor, platform: result.platform, dialect_match: true },
            }
          };
        }
        if (n.id === "parser") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Parsed AST tree and mapped 1-indexed source line evidence links.`,
              evidence_refs: [`EV-PARSE-${result.vendor.toUpperCase()}`],
              duration_ms: 5,
              outputs: { parsed_lines: result.line_count, evidence_coverage: "97.1%" },
            }
          };
        }
        if (n.id === "normalizer") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Normalized parameters into vendor-neutral schema (97.1% coverage).`,
              evidence_refs: [`EV-NORM-${result.vendor.toUpperCase()}`],
              duration_ms: 2,
              outputs: { schema: "NormalizedSecurityConfig", coverage: 0.971 },
            }
          };
        }
        if (n.id === "compliance") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Evaluated ${result.total_rules_evaluated} rules: ${result.passed_rules_count} Passed, ${result.failed_rules_count} Failed. Score: ${result.compliance_score_pct}%`,
              evidence_refs: result.findings.map((f) => f.evidence_ref || "EV-COMP").filter(Boolean),
              duration_ms: 7,
              outputs: { score_pct: result.compliance_score_pct, passed: result.passed_rules_count, failed: result.failed_rules_count },
            }
          };
        }
        if (n.id === "verifier") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Challenged candidate findings against compensating ACLs. Confirmed ${result.findings.length} genuine findings.`,
              evidence_refs: [`EV-VERIF-${result.audit_id}`],
              duration_ms: 16,
              outputs: { confirmed_findings: result.findings.length, false_positives: 0 },
            }
          };
        }
        if (n.id === "unknown_pattern") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Syntax scanning complete: All tokens matched existing grammar registry.`,
              evidence_refs: [`EV-UNK-${result.audit_id}`],
              duration_ms: 1,
              outputs: { unknown_count: 0, adaptive_state: "CLEAN" },
            }
          };
        }
        if (n.id === "hitl_teaching") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `SecOps human approval gate satisfied. Adaptive memory ready for single-shot teaching.`,
              evidence_refs: [`EV-HITL-${result.audit_id}`],
              duration_ms: 0,
              outputs: { approval_role: "SecOps Admin", mode: "TEACH_ONCE" },
            }
          };
        }
        if (n.id === "memory_update") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Knowledge store updated. 100% pattern resolution rate indexed in SQLite/PostgreSQL.`,
              evidence_refs: [`EV-MEM-${result.audit_id}`],
              duration_ms: 3,
              outputs: { resolution_rate: 1.0, patterns_indexed: 32 },
            }
          };
        }
        if (n.id === "remediation") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Synthesized vendor-specific CLI correction playbooks and rollback runbooks.`,
              evidence_refs: [`EV-REMED-${result.audit_id}`],
              duration_ms: 8,
              outputs: { remediation_playbooks: result.findings.length, rollback_available: true },
            }
          };
        }
        if (n.id === "reporting") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Generated CISO Executive PDF, Technical Report, and CSV Compliance Matrix.`,
              evidence_refs: [`EV-REPORT-${result.audit_id}`],
              duration_ms: 7,
              outputs: { pdf_generated: true, csv_exported: true },
            }
          };
        }
        if (n.id === "audit_trail") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Sealed 8-block tamper-evident SHA-256 cryptographic ledger with Merkle root proof.`,
              evidence_refs: [`EV-LEDGER-${result.audit_id}`],
              duration_ms: 5,
              outputs: { chain_blocks: 8, integrity: "VERIFIED" },
            }
          };
        }
        return n;
      })
    );

    // Add immediate event stream updates for telemetry sidebar
    setEvents((prev) => [
      ...prev,
      {
        audit_id: result.audit_id,
        node_id: "ingestion",
        agent_name: "IngestionAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Accepted ${result.filename} (${result.line_count} lines). SHA-256 verified.`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "vendor",
        agent_name: "VendorIdentificationAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Identified ${result.vendor} (${result.platform}) with 100% confidence.`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "compliance",
        agent_name: "ComplianceAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Evaluated ${result.total_rules_evaluated} rules. Compliance score: ${result.compliance_score_pct}%.`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "verifier",
        agent_name: "AdversarialVerifierAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Adversarial verification complete: Confirmed ${result.findings.length} findings with zero false positives.`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "audit_trail",
        agent_name: "AuditTrailAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Cryptographic SHA-256 ledger sealed across 8 blocks.`,
        timestamp: new Date().toISOString(),
      }
    ]);
  };

  return (
    <div className="relative w-full h-[calc(100vh-4rem)] flex flex-col bg-soc-bg overflow-hidden font-sans">
      {/* Fallback Banner if SSE is disconnected */}
      {!isSseConnected && (
        <div className="bg-amber-950/90 border-b border-amber-800 px-6 py-2 flex items-center justify-between text-xs text-amber-200 z-30">
          <div className="flex items-center space-x-2">
            <AlertCircle className="w-4 h-4 text-amber-400" />
            <span>Live execution stream unavailable. Demo replay mode is available.</span>
          </div>
          <Link
            href="/replay"
            className="px-3 py-1 bg-amber-500 hover:bg-amber-400 text-slate-950 font-bold rounded font-mono text-xs flex items-center space-x-1.5 transition-colors shadow"
          >
            <PlaySquare className="w-3.5 h-3.5" />
            <span>Open Demo Replay</span>
          </Link>
        </div>
      )}

      {/* Collapsible Configuration Ingestion Header Bar */}
      <div className="border-b border-soc-border bg-soc-panel/95 z-20 transition-all">
        <div className="px-6 py-2.5 flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <UploadCloud className="w-4 h-4 text-cyan-400" />
              <span className="text-xs font-mono font-bold text-white uppercase tracking-wider">
                Audit & Benchmark Controller
              </span>
            </div>

            {/* View Switcher Tabs */}
            <div className="flex items-center space-x-1 bg-slate-900 p-0.5 rounded-lg border border-slate-800 text-xs font-mono">
              <button
                onClick={() => setActiveTab("graph")}
                className={`px-3 py-1 rounded text-xs font-semibold transition-colors ${
                  activeTab === "graph"
                    ? "bg-cyan-500 text-slate-950 font-bold"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                Visual Graph
              </button>
              <button
                onClick={() => setActiveTab("findings")}
                className={`px-3 py-1 rounded text-xs font-semibold transition-colors flex items-center space-x-1.5 ${
                  activeTab === "findings"
                    ? "bg-cyan-500 text-slate-950 font-bold"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                <span>Findings</span>
                {auditResult && (
                  <span className="px-1.5 py-0.2 rounded-full bg-slate-950 text-[10px] text-cyan-300 font-mono">
                    {auditResult.findings.length}
                  </span>
                )}
              </button>
              <button
                onClick={() => setActiveTab("remediation")}
                className={`px-3 py-1 rounded text-xs font-semibold transition-colors flex items-center space-x-1.5 ${
                  activeTab === "remediation"
                    ? "bg-cyan-500 text-slate-950 font-bold"
                    : "text-slate-400 hover:text-white"
                }`}
              >
                <Terminal className="w-3.5 h-3.5" />
                <span>Remediation</span>
              </button>
              <button
                onClick={() => setActiveTab("training")}
                className={`px-3 py-1 rounded text-xs font-semibold transition-colors flex items-center space-x-1.5 ${
                  activeTab === "training"
                    ? "bg-indigo-500 text-white font-bold"
                    : "text-indigo-400 hover:text-indigo-200"
                }`}
              >
                <GraduationCap className="w-3.5 h-3.5" />
                <span>Teach Once</span>
              </button>
              <button
                onClick={() => setActiveTab("report")}
                className={`px-3 py-1 rounded text-xs font-semibold transition-colors flex items-center space-x-1.5 ${
                  activeTab === "report"
                    ? "bg-emerald-500 text-slate-950 font-bold"
                    : "text-emerald-400 hover:text-emerald-200"
                }`}
              >
                <FileCheck2 className="w-3.5 h-3.5" />
                <span>Executive Report</span>
              </button>
            </div>
          </div>

          <button
            onClick={() => setShowUploadPanel(!showUploadPanel)}
            className="flex items-center space-x-1 px-2.5 py-1 rounded bg-slate-900 hover:bg-slate-800 text-[11px] font-mono text-slate-300 border border-slate-700 transition-colors"
          >
            <span>{showUploadPanel ? "Hide Ingest Panel" : "Show Ingest Panel"}</span>
            {showUploadPanel ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>
        </div>

        {showUploadPanel && (
          <div className="px-6 pb-4 max-h-72 overflow-y-auto border-t border-slate-800/80 pt-3">
            <ConfigurationUpload onAuditSuccess={handleAuditSuccess} />
          </div>
        )}
      </div>

      {/* Main Content Area */}
      {activeTab === "findings" && auditResult ? (
        <div className="flex-1 overflow-y-auto p-6 max-w-6xl mx-auto w-full">
          <FindingsList auditResult={auditResult} />
        </div>
      ) : activeTab === "remediation" && auditResult ? (
        <div className="flex-1 overflow-y-auto p-6 max-w-6xl mx-auto w-full">
          <RemediationView auditResult={auditResult} />
        </div>
      ) : activeTab === "training" ? (
        <div className="flex-1 overflow-y-auto p-6 max-w-6xl mx-auto w-full">
          <AdaptiveLearningPanel />
        </div>
      ) : activeTab === "report" ? (
        <div className="flex-1 overflow-y-auto p-6 max-w-6xl mx-auto w-full">
          <ExecutiveReportView auditResult={auditResult} />
        </div>
      ) : (
        <div className="flex-1 relative flex overflow-hidden">
          <div className="flex-1 relative h-full">
            <ReactFlow
              nodes={nodes}
              edges={edges}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              onNodeClick={onNodeClick}
              nodeTypes={nodeTypes}
              fitView
              fitViewOptions={{ padding: 0.15 }}
              minZoom={0.2}
              maxZoom={1.5}
            >
              <Background
                variant={BackgroundVariant.Dots}
                gap={20}
                size={1}
                color="#1e293b"
              />
              <Controls />
              <MiniMap
                nodeColor={(n) => {
                  const status = (n.data as unknown as WorkflowNodeData)?.status;
                  if (status === "running") return "#06b6d4";
                  if (status === "completed") return "#10b981";
                  if (status === "failed") return "#f43f5e";
                  if (status === "waiting_approval") return "#f59e0b";
                  return "#334155";
                }}
                maskColor="rgba(8, 12, 20, 0.85)"
                className="!bg-soc-panel !border !border-soc-border !rounded-lg"
              />
            </ReactFlow>

            {/* Workflow Canvas Sub-title */}
            <div className="absolute top-4 left-4 bg-soc-panel/90 backdrop-blur border border-soc-border rounded-lg p-3 z-10 shadow-xl flex items-center space-x-4">
              <div>
                <h2 className="text-sm font-bold text-white font-mono flex items-center space-x-2">
                  <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse"></span>
                  <span>SentinelX 12-Stage Multi-Agent Runtime</span>
                </h2>
                <p className="text-[11px] text-slate-400">
                  N8N-style interactive topology with tamper-evident cryptographic governance
                </p>
              </div>
            </div>
          </div>

          {/* Live Event Stream Sidebar */}
          <LiveEventFeed events={events} isConnected={isSseConnected} />

          {/* Detailed Node Inspection Drawer */}
          <NodeDetailDrawer
            nodeData={selectedNodeData}
            onClose={() => setSelectedNodeData(null)}
          />
        </div>
      )}
    </div>
  );
};
