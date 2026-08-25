"use client";

import React, { useEffect, useState } from "react";
import { WorkflowCanvas } from "@/components/workflow/WorkflowCanvas";
import { fetchWorkflowTemplate } from "@/lib/api";
import { WorkflowGraphResponse } from "@/lib/types";
import { Loader2 } from "lucide-react";

// Fallback initial graph if backend is booting
const DEFAULT_INITIAL_GRAPH: WorkflowGraphResponse = {
  audit_id: "template",
  status: "PENDING",
  total_duration_ms: 0,
  nodes: [
    {
      id: "upload",
      type: "agentNode",
      position: { x: 50, y: 180 },
      data: {
        id: "upload",
        label: "Config Ingestion",
        agent_name: "IngestionAgent",
        stage_number: 1,
        status: "completed",
        duration_ms: 45,
        confidence: 1.0,
        summary: "Ingested router config and calculated SHA-256 hash",
        evidence_refs: ["EV-ING-001"],
        provider: "local",
        tool_calls: [],
      }
    },
    {
      id: "orchestrator",
      type: "agentNode",
      position: { x: 340, y: 180 },
      data: {
        id: "orchestrator",
        label: "Audit Orchestrator",
        agent_name: "OrchestratorAgent",
        stage_number: 2,
        status: "running",
        duration_ms: 120,
        confidence: 0.99,
        summary: "Generating structured audit execution plan",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        tool_calls: [],
      }
    },
    {
      id: "vendor",
      type: "agentNode",
      position: { x: 630, y: 180 },
      data: {
        id: "vendor",
        label: "Vendor Identification",
        agent_name: "VendorIdentificationAgent",
        stage_number: 3,
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Extract vendor family and OS profile",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        tool_calls: [],
      }
    },
    {
      id: "parser",
      type: "agentNode",
      position: { x: 920, y: 180 },
      data: {
        id: "parser",
        label: "Config Parser",
        agent_name: "ConfigurationIntelligenceAgent",
        stage_number: 4,
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Parse AST and extract security lines with line numbers",
        evidence_refs: [],
        provider: "local",
        tool_calls: [],
      }
    },
    {
      id: "normalizer",
      type: "agentNode",
      position: { x: 1210, y: 180 },
      data: {
        id: "normalizer",
        label: "Normalization Engine",
        agent_name: "NormalizationAgent",
        stage_number: 5,
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Map parameters to vendor-neutral schema",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        tool_calls: [],
      }
    },
    {
      id: "compliance",
      type: "agentNode",
      position: { x: 1500, y: 180 },
      data: {
        id: "compliance",
        label: "Deterministic Compliance",
        agent_name: "ComplianceAgent",
        stage_number: 6,
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Evaluate CIS/NIST rules deterministically",
        evidence_refs: [],
        provider: "local",
        tool_calls: [],
      }
    },
    {
      id: "risk",
      type: "agentNode",
      position: { x: 1790, y: 180 },
      data: {
        id: "risk",
        label: "Risk Analyzer",
        agent_name: "RiskAgent",
        stage_number: 7,
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Calculate contextual CVSS and asset impact",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        tool_calls: [],
      }
    },
    {
      id: "verifier",
      type: "agentNode",
      position: { x: 2080, y: 180 },
      data: {
        id: "verifier",
        label: "Adversarial Verifier",
        agent_name: "AdversarialVerifierAgent",
        stage_number: 8,
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Challenge findings to eliminate false positives",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        tool_calls: [],
      }
    },
    {
      id: "remediation",
      type: "agentNode",
      position: { x: 2370, y: 180 },
      data: {
        id: "remediation",
        label: "Remediation Engine",
        agent_name: "RemediationAgent",
        stage_number: 9,
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Synthesize vendor CLI fix and rollback commands",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        tool_calls: [],
      }
    },
    {
      id: "approval",
      type: "agentNode",
      position: { x: 2660, y: 180 },
      data: {
        id: "approval",
        label: "Human Approval Gateway",
        agent_name: "HumanApprovalAgent",
        stage_number: 10,
        status: "waiting_approval",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Awaiting SecOps administrator verification",
        evidence_refs: [],
        provider: "local",
        tool_calls: [],
      }
    }
  ],
  edges: [
    { id: "e1-2", source: "upload", target: "orchestrator", animated: true },
    { id: "e2-3", source: "orchestrator", target: "vendor", animated: true },
    { id: "e3-4", source: "vendor", target: "parser" },
    { id: "e4-5", source: "parser", target: "normalizer" },
    { id: "e5-6", source: "normalizer", target: "compliance" },
    { id: "e6-7", source: "compliance", target: "risk" },
    { id: "e7-8", source: "risk", target: "verifier" },
    { id: "e8-9", source: "verifier", target: "remediation" },
    { id: "e9-10", source: "remediation", target: "approval" },
  ]
};

export default function WorkflowPage() {
  const [graphData, setGraphData] = useState<WorkflowGraphResponse>(DEFAULT_INITIAL_GRAPH);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    async function loadTemplate() {
      try {
        const data = await fetchWorkflowTemplate();
        if (data && data.nodes && data.nodes.length > 0) {
          setGraphData(data);
        }
      } catch (err) {
        console.warn("Using default initial visual graph template:", err);
      }
    }
    loadTemplate();
  }, []);

  return (
    <div className="w-full h-full flex-1">
      <WorkflowCanvas initialGraph={graphData} />
    </div>
  );
}
