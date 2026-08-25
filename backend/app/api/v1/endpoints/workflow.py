"""
Workflow Graph and Real-Time Telemetry Endpoints.
"""

import asyncio
from typing import List, Optional
from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
import json

from app.core.events import event_bus
from app.schemas.workflow import WorkflowGraphResponse, WorkflowNode, WorkflowNodeData, WorkflowEdge

router = APIRouter()

# Canonical 10-stage pipeline topology definition
PIPELINE_STAGES = [
    {"id": "upload", "label": "Config Ingestion", "agent": "IngestionAgent", "x": 50, "y": 150},
    {"id": "orchestrator", "label": "Audit Orchestrator", "agent": "OrchestratorAgent", "x": 280, "y": 150},
    {"id": "vendor", "label": "Vendor Identification", "agent": "VendorIdentificationAgent", "x": 510, "y": 150},
    {"id": "parser", "label": "Config Parser", "agent": "ConfigurationIntelligenceAgent", "x": 740, "y": 150},
    {"id": "normalizer", "label": "Normalization Engine", "agent": "NormalizationAgent", "x": 970, "y": 150},
    {"id": "compliance", "label": "Deterministic Compliance", "agent": "ComplianceAgent", "x": 1200, "y": 150},
    {"id": "risk", "label": "Risk Analyzer", "agent": "RiskAgent", "x": 1430, "y": 150},
    {"id": "verifier", "label": "Adversarial Verifier", "agent": "AdversarialVerifierAgent", "x": 1660, "y": 150},
    {"id": "remediation", "label": "Remediation Engine", "agent": "RemediationAgent", "x": 1890, "y": 150},
    {"id": "validation", "label": "Remediation Validator", "agent": "ValidationAgent", "x": 2120, "y": 150},
    {"id": "approval", "label": "Human Approval Gateway", "agent": "HumanApprovalAgent", "x": 2350, "y": 150},
    {"id": "report", "label": "Audit Report Generator", "agent": "ReportAgent", "x": 2580, "y": 150},
    {"id": "memory", "label": "Adaptive Learning Memory", "agent": "LearningMemoryAgent", "x": 2810, "y": 150},
]


@router.get("/graph/template", response_model=WorkflowGraphResponse)
async def get_workflow_graph_template():
    """Retrieve the standard 10-stage SentinelX React Flow visual topology."""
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
                summary=f"Waiting to execute {stage['label']}",
                evidence_refs=[],
                provider="nvidia",
                model="nvidia/nemotron-3-ultra-550b-a55b"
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
