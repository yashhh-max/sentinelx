"""Test EventBus broadcast, subscriber lifecycle, and history tracking."""

import pytest
import asyncio
from app.core.events import EventBus


@pytest.mark.asyncio
async def test_event_bus_publish_and_subscribe():
    bus = EventBus()
    queue = bus.subscribe()

    test_event = {
        "audit_id": "audit-123",
        "node_id": "compliance",
        "agent_name": "ComplianceAgent",
        "event_type": "STAGE_STARTED",
        "status": "running",
        "message": "Starting evaluation"
    }

    await bus.publish(test_event)
    received = await asyncio.wait_for(queue.get(), timeout=1.0)

    assert received["audit_id"] == "audit-123"
    assert received["agent_name"] == "ComplianceAgent"
    assert "timestamp" in received

    bus.unsubscribe(queue)


@pytest.mark.asyncio
async def test_event_bus_history():
    bus = EventBus()
    for i in range(5):
        await bus.publish({
            "audit_id": "audit-test",
            "node_id": f"node-{i}",
            "agent_name": "TestAgent",
            "event_type": "STAGE_PROGRESS",
            "status": "running",
            "message": f"Step {i}"
        })

    history = bus.get_recent_events("audit-test", limit=3)
    assert len(history) == 3
    assert history[-1]["message"] == "Step 4"
