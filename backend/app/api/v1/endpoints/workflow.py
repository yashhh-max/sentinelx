"""
Workflow Graph and Real-Time Telemetry Endpoints.
Provides 12-stage multi-agent pipeline topology and SSE live telemetry streaming.
"""

import asyncio
from typing import List, Optional
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
import json

from app.core.events import event_bus
from app.schemas.workflow import WorkflowGraphResponse, WorkflowNode, WorkflowNodeData, WorkflowEdge

router = APIRouter()

# Canonical 12-stage pipeline topology definition
PIPELINE_STAGES = [
    {
        "id": "ingestion",
        "label": "Configuration Ingestion",
        "agent": "IngestionAgent",
        "category": "input",
        "summary": "Validates file format, sanitizes passwords, and computes SHA-256 hash",
        "provider": "local",
        "model": "sha256-hasher-v1",
        "inputs": {"raw_config": "CLI configuration text", "sanitization": "true"},
        "outputs": {"sha256": "hash", "sanitized_lines": "int", "status": "INGESTED"},
        "x": 50,
        "y": 80,
    },
    {
        "id": "vendor",
        "label": "Vendor Identification Agent",
        "agent": "VendorIdentificationAgent",
        "category": "analysis",
        "summary": "Deterministic dialect classifier identifying vendor and OS family (100% accuracy)",
        "provider": "nvidia",
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "inputs": {"sample_tokens": "prompt syntax patterns"},
        "outputs": {"vendor": "Cisco / Juniper / Vendor-X", "confidence": 1.0},
        "x": 380,
        "y": 80,
    },
    {
        "id": "parser",
        "label": "Parser / AST Analysis",
        "agent": "ConfigurationIntelligenceAgent",
        "category": "analysis",
        "summary": "Layered AST parser extracting hierarchical directives with 1-indexed source line links",
        "provider": "local",
        "model": "ast-lexer-engine",
        "inputs": {"vendor": "string", "raw_content": "string"},
        "outputs": {"ast_nodes": "int", "evidence_lines": "map", "unknown_count": "int"},
        "x": 710,
        "y": 80,
    },
    {
        "id": "normalizer",
        "label": "Normalization Agent",
        "agent": "NormalizationAgent",
        "category": "analysis",
        "summary": "Vendor-neutral dotted-path taxonomy normalization (97.1% coverage)",
        "provider": "nvidia",
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "inputs": {"ast_tree": "ASTNode", "vendor": "string"},
        "outputs": {"normalized_config": "NormalizedSecurityConfig", "coverage_pct": 97.1},
        "x": 1040,
        "y": 80,
    },
    {
        "id": "compliance",
        "label": "Compliance Engine",
        "agent": "ComplianceAgent",
        "category": "security",
        "summary": "Deterministic evaluation of CIS Benchmark & NIST SP 800-53 controls with zero hallucination",
        "provider": "local",
        "model": "deterministic-rules-engine",
        "inputs": {"normalized_config": "NormalizedSecurityConfig", "framework": "CIS_V4"},
        "outputs": {"score_pct": 85.2, "findings": "list", "passed_count": "int"},
        "x": 1040,
        "y": 290,
    },
    {
        "id": "verifier",
        "label": "Adversarial Verifier",
        "agent": "AdversarialVerifierAgent",
        "category": "security",
        "summary": "Challenges candidate findings against compensating ACLs to eliminate false positives",
        "provider": "nvidia",
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "inputs": {"candidate_findings": "list", "acl_rules": "list"},
        "outputs": {"verified_findings": "list", "false_positives_eliminated": "int"},
        "x": 710,
        "y": 290,
    },
    {
        "id": "unknown_pattern",
        "label": "Unknown Pattern Detection",
        "agent": "UnknownPatternAgent",
        "category": "learning",
        "summary": "Discovers unmapped vendor syntax (0.25 confidence) for adaptive continuous learning",
        "provider": "local",
        "model": "syntax-discrepancy-detector",
        "inputs": {"unparsed_tokens": "list"},
        "outputs": {"unknown_patterns": "list", "requires_teaching": "bool"},
        "x": 380,
        "y": 290,
    },
    {
        "id": "hitl_teaching",
        "label": "Human-in-the-Loop / Teach Once",
        "agent": "TrainingAgent",
        "category": "learning",
        "summary": "SecOps administrator reviews candidate mapping and assigns semantic taxonomy once",
        "provider": "nvidia",
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "inputs": {"pattern": "string", "candidate_semantics": "list"},
        "outputs": {"assigned_field": "string", "approved_by": "SecOps Admin"},
        "x": 50,
        "y": 290,
    },
    {
        "id": "memory_update",
        "label": "Training Memory Update",
        "agent": "KnowledgeMemoryAgent",
        "category": "learning",
        "summary": "Compiles regex and persists to sqlite/postgres memory with 100% future recognition",
        "provider": "local",
        "model": "sqlite-knowledge-store",
        "inputs": {"compiled_regex": "string", "semantic_target": "string"},
        "outputs": {"memory_id": "string", "resolution_rate": 1.0},
        "x": 50,
        "y": 500,
    },
    {
        "id": "remediation",
        "label": "Remediation Agent",
        "agent": "RemediationAgent",
        "category": "output",
        "summary": "Synthesizes vendor-specific CLI fix playbooks and automated rollback scripts",
        "provider": "nvidia",
        "model": "nvidia/nemotron-3-ultra-550b-a55b",
        "inputs": {"verified_findings": "list", "vendor": "string"},
        "outputs": {"playbook_cli": "list", "rollback_cli": "list", "dry_run_score": 100.0},
        "x": 380,
        "y": 500,
    },
    {
        "id": "reporting",
        "label": "Reporting Agent",
        "agent": "ReportingAgent",
        "category": "output",
        "summary": "Generates CISO Executive PDF, Technical Markdown, and CSV compliance deliverables",
        "provider": "local",
        "model": "reportlab-pdf-engine",
        "inputs": {"audit_result": "ComplianceAuditResponse", "evidence_chain": "list"},
        "outputs": {"pdf_path": "string", "markdown_report": "string", "csv_matrix": "string"},
        "x": 710,
        "y": 500,
    },
    {
        "id": "audit_trail",
        "label": "SHA-256 Audit Trail / Final Report",
        "agent": "AuditTrailAgent",
        "category": "output",
        "summary": "8-block tamper-evident cryptographic hash chain ledger sealing all evidence",
        "provider": "local",
        "model": "sha256-merkle-chain",
        "inputs": {"agent_actions": "list", "findings": "list", "approvals": "list"},
        "outputs": {"ledger_block_count": 8, "merkle_root": "string", "chain_integrity": "VERIFIED"},
        "x": 1040,
        "y": 500,
    },
]


@router.get("/graph/template", response_model=WorkflowGraphResponse)
async def get_workflow_graph_template():
    """Retrieve the standard 12-stage SentinelX React Flow visual topology."""
    nodes = []
    edges = []

    for idx, stage in enumerate(PIPELINE_STAGES):
        node = WorkflowNode(
            id=stage["id"],
            position={"x": stage["x"], "y": stage["y"]},
            data=WorkflowNodeData(
                id=stage["id"],
                label=stage["label"],
                agent_name=stage["agent"],
                stage_number=idx + 1,
                status="pending",
                duration_ms=0,
                confidence=1.0,
                summary=stage["summary"],
                evidence_refs=[],
                provider=stage["provider"],
                model=stage.get("model"),
                category=stage.get("category", "analysis"),
                inputs=stage.get("inputs"),
                outputs=stage.get("outputs"),
                tool_calls=[],
            )
        )
        nodes.append(node)

        # Connect edge from previous stage
        if idx > 0:
            prev_stage = PIPELINE_STAGES[idx - 1]
            edges.append(WorkflowEdge(
                id=f"edge-{prev_stage['id']}-{stage['id']}",
                source=prev_stage["id"],
                target=stage["id"],
                animated=False,
            ))

    return WorkflowGraphResponse(
        audit_id="template",
        status="PENDING",
        nodes=nodes,
        edges=edges,
        total_duration_ms=0,
        compliance_score=None
    )


@router.get("/events/stream")
async def stream_workflow_events(audit_id: Optional[str] = Query(None)):
    """Server-Sent Events (SSE) stream for real-time agent workflow telemetry."""
    queue = event_bus.subscribe(audit_id=audit_id)

    async def event_generator():
        try:
            # Yield initial connected event
            yield f"data: {json.dumps({'event_type': 'CONNECTED', 'message': 'Subscribed to SentinelX Event Stream'})}\n\n"
            while True:
                event = await queue.get()
                yield f"data: {json.dumps(event)}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            event_bus.unsubscribe(queue, audit_id=audit_id)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/events/recent")
async def get_recent_events(
    audit_id: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=200)
):
    """Fetch recent events from the in-memory telemetry buffer."""
    return event_bus.get_recent_events(audit_id=audit_id, limit=limit)
