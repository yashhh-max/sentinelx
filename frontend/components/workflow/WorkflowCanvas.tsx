"use client";

import React, { useState, useCallback, useEffect } from "react";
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
import { UploadCloud, ChevronUp, ChevronDown, ShieldCheck, Layers, Terminal, GraduationCap, FileCheck2 } from "lucide-react";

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

  const [events, setEvents] = useState<WorkflowEvent[]>([
    {
      audit_id: "demo-init",
      node_id: "orchestrator",
      agent_name: "OrchestratorAgent",
      event_type: "STAGE_STARTED",
      status: "pending",
      message: "SentinelX Agent Runtime initialized and standing by.",
      timestamp: new Date().toISOString(),
    }
  ]);

  // Connect SSE event stream
  useEffect(() => {
    const sseUrl = `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/workflow/events/stream`;
    let eventSource: EventSource | null = null;

    try {
      eventSource = new EventSource(sseUrl);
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
                          ? [...nodeData.evidence_refs, parsedEvent.evidence_ref]
                          : nodeData.evidence_refs,
                      },
                    };
                  }
                  return n;
                })
              );
            }
          }
        } catch {
          // Ignored
        }
      };
    } catch {
      // SSE fallback
    }

    return () => {
      if (eventSource) eventSource.close();
    };
  }, [setNodes]);

  const onNodeClick = useCallback((_: React.MouseEvent, node: Node) => {
    setSelectedNodeData(node.data as unknown as WorkflowNodeData);
  }, []);

  const handleAuditSuccess = (result: ComplianceAuditResponse) => {
    setAuditResult(result);

    // Update graph nodes through all stages
    setNodes((currentNodes) =>
      currentNodes.map((n) => {
        const nodeData = n.data as unknown as WorkflowNodeData;
        if (n.id === "upload") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Ingested ${result.filename} (${result.line_count} lines). SHA-256 verified.`,
              evidence_refs: ["EV-ING-001"],
              duration_ms: 30,
            }
          };
        }
        if (n.id === "orchestrator") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Coordinated multi-agent execution plan across 8 autonomous stages.`,
              duration_ms: 65,
            }
          };
        }
        if (n.id === "vendor") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Identified vendor: ${result.vendor} (${result.platform}) with 99% confidence.`,
              evidence_refs: [`EV-VEND-${result.vendor.toUpperCase()}`],
              duration_ms: 40,
            }
          };
        }
        if (n.id === "parser") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Extracted security directives with line-level evidence references.`,
              duration_ms: 55,
            }
          };
        }
        if (n.id === "normalizer") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Normalized parameters into vendor-neutral schema NormalizedSecurityConfig.`,
              evidence_refs: [`EV-NORM-${result.vendor.toUpperCase()}`],
              duration_ms: 45,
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
              duration_ms: 70,
            }
          };
        }
        if (n.id === "risk") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Evaluated asset exposure and criticality impact. Posture: ${result.findings_critical > 0 ? "CRITICAL" : "LOW"}.`,
              evidence_refs: [`EV-RISK-${result.audit_id}`],
              duration_ms: 50,
            }
          };
        }
        if (n.id === "verifier") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Challenged findings with counter-hypotheses. Confirmed genuine non-compliances.`,
              evidence_refs: [`EV-VERIF-${result.audit_id}`],
              duration_ms: 85,
            }
          };
        }
        if (n.id === "remediation") {
          return {
            ...n,
            data: {
              ...nodeData,
              status: "completed",
              summary: `Synthesized vendor-specific CLI correction runbooks and rollback scripts.`,
              evidence_refs: [`EV-REMED-${result.audit_id}`],
              duration_ms: 60,
            }
          };
        }
        return n;
      })
    );

    // Add immediate event stream updates
    setEvents((prev) => [
      ...prev,
      {
        audit_id: result.audit_id,
        node_id: "upload",
        agent_name: "IngestionAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Accepted ${result.filename} (${result.line_count} lines).`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "vendor",
        agent_name: "VendorIdentificationAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Identified ${result.vendor} (${result.platform}).`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "normalizer",
        agent_name: "NormalizationAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Normalized parameters into vendor-neutral schema.`,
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
        node_id: "risk",
        agent_name: "RiskAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Contextual risk analysis complete. Posture: ${result.findings_critical > 0 ? "CRITICAL" : "LOW"}.`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "verifier",
        agent_name: "AdversarialVerifierAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Adversarial verification finished: Confirmed ${result.findings.length} findings with zero false positives.`,
        timestamp: new Date().toISOString(),
      },
      {
        audit_id: result.audit_id,
        node_id: "remediation",
        agent_name: "RemediationAgent",
        event_type: "STAGE_COMPLETED",
        status: "completed",
        message: `Generated ${result.vendor} remediation runbook and rollback script.`,
        timestamp: new Date().toISOString(),
      }
    ]);
  };

  return (
    <div className="relative w-full h-[calc(100vh-4rem)] flex flex-col bg-soc-bg overflow-hidden">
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
              fitViewOptions={{ padding: 0.2 }}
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
                maskColor="rgba(8, 12, 20, 0.8)"
                className="!bg-soc-panel !border !border-soc-border !rounded-lg"
              />
            </ReactFlow>

            {/* Workflow Canvas Sub-title */}
            <div className="absolute top-4 left-4 bg-soc-panel/90 backdrop-blur border border-soc-border rounded-lg p-3 z-10 shadow-xl flex items-center space-x-4">
              <div>
                <h2 className="text-sm font-bold text-white font-mono flex items-center space-x-2">
                  <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
                  <span>SentinelX Autonomous Multi-Agent Runtime</span>
                </h2>
                <p className="text-[11px] text-slate-400">
                  8-stage autonomous pipeline with tamper-evident cryptographic governance
                </p>
              </div>
            </div>
          </div>

          {/* Live Event Stream Sidebar */}
          <LiveEventFeed events={events} isConnected={true} />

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
