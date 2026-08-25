"""
Event bus and broadcast system for SentinelX real-time agent workflow telemetry.
Enables SSE and WebSocket streaming of agent actions, node transitions, and evidence.
"""

import asyncio
from typing import AsyncGenerator, Callable, Dict, List, Set
from datetime import datetime, timezone
import json
import logging

logger = logging.getLogger(__name__)


class EventBus:
    """In-memory event distribution hub for real-time workflow telemetry."""

    def __init__(self):
        self._subscribers: Set[asyncio.Queue] = set()
        self._audit_subscribers: Dict[str, Set[asyncio.Queue]] = {}
        self._history: List[dict] = []
        self._max_history = 1000

    def subscribe(self, audit_id: str = None) -> asyncio.Queue:
        """Register a subscriber queue for all events or events specific to an audit."""
        queue: asyncio.Queue = asyncio.Queue(maxsize=100)
        if audit_id:
            if audit_id not in self._audit_subscribers:
                self._audit_subscribers[audit_id] = set()
            self._audit_subscribers[audit_id].add(queue)
        else:
            self._subscribers.add(queue)
        return queue

    def unsubscribe(self, queue: asyncio.Queue, audit_id: str = None) -> None:
        """Remove a subscriber queue."""
        if audit_id and audit_id in self._audit_subscribers:
            self._audit_subscribers[audit_id].discard(queue)
            if not self._audit_subscribers[audit_id]:
                del self._audit_subscribers[audit_id]
        else:
            self._subscribers.discard(queue)

    async def publish(self, event: dict) -> None:
        """
        Broadcast an event to relevant subscribers.
        Ensures standard metadata (timestamp) is present.
        """
        if "timestamp" not in event:
            event["timestamp"] = datetime.now(timezone.utc).isoformat()

        # Retain recent history
        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history.pop(0)

        audit_id = event.get("audit_id")
        targets: Set[asyncio.Queue] = set(self._subscribers)
        
        if audit_id and audit_id in self._audit_subscribers:
            targets.update(self._audit_subscribers[audit_id])

        for queue in targets:
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                logger.warning("Event queue full, dropping event for a slow subscriber.")

    def get_recent_events(self, audit_id: str = None, limit: int = 50) -> List[dict]:
        """Retrieve recent events from in-memory history."""
        if audit_id:
            filtered = [e for e in self._history if e.get("audit_id") == audit_id]
            return filtered[-limit:]
        return self._history[-limit:]


# Global event bus singleton
event_bus = EventBus()
