"use client";

import React, { useEffect, useState } from "react";
import { WorkflowCanvas } from "@/components/workflow/WorkflowCanvas";
import { fetchWorkflowTemplate } from "@/lib/api";
import { WorkflowGraphResponse } from "@/lib/types";

// Canonical 12-Stage Fallback Initial Visual Topology
const DEFAULT_INITIAL_GRAPH: WorkflowGraphResponse = {
  audit_id: "template",
  status: "PENDING",
  total_duration_ms: 0,
  nodes: [
    {
      id: "ingestion",
      type: "agentNode",
      position: { x: 50, y: 80 },
      data: {
        id: "ingestion",
        label: "Configuration Ingestion",
        agent_name: "IngestionAgent",
        stage_number: 1,
        category: "input",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Validates file format, sanitizes passwords, and computes SHA-256 hash",
        evidence_refs: [],
        provider: "local",
        model: "sha256-hasher-v1",
        inputs: { raw_config: "CLI configuration text", sanitization: true },
        outputs: { sha256: "hash", sanitized_lines: "int", status: "INGESTED" },
        tool_calls: [],
      }
    },
    {
      id: "vendor",
      type: "agentNode",
      position: { x: 380, y: 80 },
      data: {
        id: "vendor",
        label: "Vendor Identification Agent",
        agent_name: "VendorIdentificationAgent",
        stage_number: 2,
        category: "analysis",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Deterministic dialect classifier identifying vendor and OS family (100% accuracy)",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        inputs: { sample_tokens: "prompt syntax patterns" },
        outputs: { vendor: "Cisco / Juniper / Vendor-X", confidence: 1.0 },
        tool_calls: [],
      }
    },
    {
      id: "parser",
      type: "agentNode",
      position: { x: 710, y: 80 },
      data: {
        id: "parser",
        label: "Parser / AST Analysis",
        agent_name: "ConfigurationIntelligenceAgent",
        stage_number: 3,
        category: "analysis",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Layered AST parser extracting hierarchical directives with 1-indexed source line links",
        evidence_refs: [],
        provider: "local",
        model: "ast-lexer-engine",
        inputs: { vendor: "string", raw_content: "string" },
        outputs: { ast_nodes: "int", evidence_lines: "map", unknown_count: 0 },
        tool_calls: [],
      }
    },
    {
      id: "normalizer",
      type: "agentNode",
      position: { x: 1040, y: 80 },
      data: {
        id: "normalizer",
        label: "Normalization Agent",
        agent_name: "NormalizationAgent",
        stage_number: 4,
        category: "analysis",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Vendor-neutral dotted-path taxonomy normalization (97.1% coverage)",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        inputs: { ast_tree: "ASTNode", vendor: "string" },
        outputs: { normalized_config: "NormalizedSecurityConfig", coverage_pct: 97.1 },
        tool_calls: [],
      }
    },
    {
      id: "compliance",
      type: "agentNode",
      position: { x: 1040, y: 290 },
      data: {
        id: "compliance",
        label: "Compliance Engine",
        agent_name: "ComplianceAgent",
        stage_number: 5,
        category: "security",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Deterministic evaluation of CIS Benchmark & NIST SP 800-53 controls with zero hallucination",
        evidence_refs: [],
        provider: "local",
        model: "deterministic-rules-engine",
        inputs: { normalized_config: "NormalizedSecurityConfig", framework: "CIS_V4" },
        outputs: { score_pct: 85.2, findings: "list", passed_count: "int" },
        tool_calls: [],
      }
    },
    {
      id: "verifier",
      type: "agentNode",
      position: { x: 710, y: 290 },
      data: {
        id: "verifier",
        label: "Adversarial Verifier",
        agent_name: "AdversarialVerifierAgent",
        stage_number: 6,
        category: "security",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Challenges candidate findings against compensating ACLs to eliminate false positives",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        inputs: { candidate_findings: "list", acl_rules: "list" },
        outputs: { verified_findings: "list", false_positives_eliminated: 0 },
        tool_calls: [],
      }
    },
    {
      id: "unknown_pattern",
      type: "agentNode",
      position: { x: 380, y: 290 },
      data: {
        id: "unknown_pattern",
        label: "Unknown Pattern Detection",
        agent_name: "UnknownPatternAgent",
        stage_number: 7,
        category: "learning",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Discovers unmapped vendor syntax (0.25 confidence) for adaptive continuous learning",
        evidence_refs: [],
        provider: "local",
        model: "syntax-discrepancy-detector",
        inputs: { unparsed_tokens: "list" },
        outputs: { unknown_patterns: "list", requires_teaching: false },
        tool_calls: [],
      }
    },
    {
      id: "hitl_teaching",
      type: "agentNode",
      position: { x: 50, y: 290 },
      data: {
        id: "hitl_teaching",
        label: "Human-in-the-Loop / Teach Once",
        agent_name: "TrainingAgent",
        stage_number: 8,
        category: "learning",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "SecOps administrator reviews candidate mapping and assigns semantic taxonomy once",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        inputs: { pattern: "string", candidate_semantics: "list" },
        outputs: { assigned_field: "string", approved_by: "SecOps Admin" },
        tool_calls: [],
      }
    },
    {
      id: "memory_update",
      type: "agentNode",
      position: { x: 50, y: 500 },
      data: {
        id: "memory_update",
        label: "Training Memory Update",
        agent_name: "KnowledgeMemoryAgent",
        stage_number: 9,
        category: "learning",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Compiles regex and persists to sqlite/postgres memory with 100% future recognition",
        evidence_refs: [],
        provider: "local",
        model: "sqlite-knowledge-store",
        inputs: { compiled_regex: "string", semantic_target: "string" },
        outputs: { memory_id: "string", resolution_rate: 1.0 },
        tool_calls: [],
      }
    },
    {
      id: "remediation",
      type: "agentNode",
      position: { x: 380, y: 500 },
      data: {
        id: "remediation",
        label: "Remediation Agent",
        agent_name: "RemediationAgent",
        stage_number: 10,
        category: "output",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Synthesizes vendor-specific CLI fix playbooks and automated rollback scripts",
        evidence_refs: [],
        provider: "nvidia",
        model: "nvidia/nemotron-3-ultra-550b-a55b",
        inputs: { verified_findings: "list", vendor: "string" },
        outputs: { playbook_cli: "list", rollback_cli: "list", dry_run_score: 100.0 },
        tool_calls: [],
      }
    },
    {
      id: "reporting",
      type: "agentNode",
      position: { x: 710, y: 500 },
      data: {
        id: "reporting",
        label: "Reporting Agent",
        agent_name: "ReportingAgent",
        stage_number: 11,
        category: "output",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "Generates CISO Executive PDF, Technical Markdown, and CSV compliance deliverables",
        evidence_refs: [],
        provider: "local",
        model: "reportlab-pdf-engine",
        inputs: { audit_result: "ComplianceAuditResponse", evidence_chain: "list" },
        outputs: { pdf_path: "string", markdown_report: "string", csv_matrix: "string" },
        tool_calls: [],
      }
    },
    {
      id: "audit_trail",
      type: "agentNode",
      position: { x: 1040, y: 500 },
      data: {
        id: "audit_trail",
        label: "SHA-256 Audit Trail / Final Report",
        agent_name: "AuditTrailAgent",
        stage_number: 12,
        category: "output",
        status: "pending",
        duration_ms: 0,
        confidence: 1.0,
        summary: "8-block tamper-evident cryptographic hash chain ledger sealing all evidence",
        evidence_refs: [],
        provider: "local",
        model: "sha256-merkle-chain",
        inputs: { agent_actions: "list", findings: "list", approvals: "list" },
        outputs: { ledger_block_count: 8, merkle_root: "string", chain_integrity: "VERIFIED" },
        tool_calls: [],
      }
    }
  ],
  edges: [
    { id: "e1-2", source: "ingestion", target: "vendor" },
    { id: "e2-3", source: "vendor", target: "parser" },
    { id: "e3-4", source: "parser", target: "normalizer" },
    { id: "e4-5", source: "normalizer", target: "compliance" },
    { id: "e5-6", source: "compliance", target: "verifier" },
    { id: "e6-7", source: "verifier", target: "unknown_pattern" },
    { id: "e7-8", source: "unknown_pattern", target: "hitl_teaching" },
    { id: "e8-9", source: "hitl_teaching", target: "memory_update" },
    { id: "e9-10", source: "memory_update", target: "remediation" },
    { id: "e10-11", source: "remediation", target: "reporting" },
    { id: "e11-12", source: "reporting", target: "audit_trail" },
  ]
};

export default function WorkflowPage() {
  const [graphData, setGraphData] = useState<WorkflowGraphResponse>(DEFAULT_INITIAL_GRAPH);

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
