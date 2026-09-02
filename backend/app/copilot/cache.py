"""
High-Performance Request and Session-Scoped In-Memory Cache for SentinelX Copilot.
Prevents redundant database queries and tool re-executions during multi-turn SecOps conversations.
"""

import time
import hashlib
import json
import logging
from typing import Any, Dict, Optional, Tuple

logger = logging.getLogger(__name__)


class CopilotCache:
    """
    LRU / TTL session cache storing deterministic tool outputs, entity snapshots,
    and precomputed finding summaries.
    """

    def __init__(self, default_ttl_seconds: int = 300, max_entries: int = 1000):
        self.default_ttl = default_ttl_seconds
        self.max_entries = max_entries
        self._store: Dict[str, Tuple[float, Any]] = {}
        self._stats = {"hits": 0, "misses": 0, "sets": 0}

    def _hash_args(self, tool_name: str, arguments: Dict[str, Any], session_id: Optional[str] = None) -> str:
        """Create a deterministic hash for a tool call within a session."""
        sorted_args = sorted(arguments.items())
        serialized = f"{session_id or 'global'}:{tool_name}:{sorted_args}"
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def get_tool_result(self, tool_name: str, arguments: Dict[str, Any], session_id: Optional[str] = None) -> Optional[Any]:
        """Fetch cached tool result if present and within TTL."""
        key = self._hash_args(tool_name, arguments, session_id)
        return self.get(key)

    def set_tool_result(self, tool_name: str, arguments: Dict[str, Any], result: Any, session_id: Optional[str] = None, ttl: Optional[int] = None) -> None:
        """Cache tool output under hashed key."""
        key = self._hash_args(tool_name, arguments, session_id)
        self.set(key, result, ttl=ttl)

    def get_entity(self, entity_type: str, entity_id: str, session_id: Optional[str] = None) -> Optional[Any]:
        """Fetch cached entity (e.g., finding, device, audit)."""
        key = f"entity:{session_id or 'global'}:{entity_type.lower()}:{entity_id}"
        return self.get(key)

    def set_entity(self, entity_type: str, entity_id: str, data: Any, session_id: Optional[str] = None, ttl: Optional[int] = None) -> None:
        """Cache an entity snapshot."""
        key = f"entity:{session_id or 'global'}:{entity_type.lower()}:{entity_id}"
        self.set(key, data, ttl=ttl)

    def get(self, key: str) -> Optional[Any]:
        """Direct key retrieval with TTL expiration check."""
        if key in self._store:
            expiry, value = self._store[key]
            if time.time() < expiry:
                self._stats["hits"] += 1
                return value
            else:
                del self._store[key]
        self._stats["misses"] += 1
        return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Store a value with expiration timestamp."""
        # Evict oldest if capacity exceeded
        if len(self._store) >= self.max_entries:
            oldest_key = min(self._store.keys(), key=lambda k: self._store[k][0])
            del self._store[oldest_key]

        expiry = time.time() + (ttl or self.default_ttl)
        self._store[key] = (expiry, value)
        self._stats["sets"] += 1

    def invalidate_session(self, session_id: str) -> int:
        """Clear all cache entries belonging to a given session."""
        keys_to_delete = [k for k in self._store if k.startswith(session_id) or f":{session_id}:" in k]
        for k in keys_to_delete:
            del self._store[k]
        return len(keys_to_delete)

    def clear(self) -> None:
        """Flush entire cache."""
        self._store.clear()

    @property
    def stats(self) -> Dict[str, Any]:
        """Return cache hit/miss statistics."""
        total = self._stats["hits"] + self._stats["misses"]
        hit_ratio = (self._stats["hits"] / total) if total > 0 else 0.0
        return {
            "hits": self._stats["hits"],
            "misses": self._stats["misses"],
            "hit_ratio_pct": round(hit_ratio * 100, 2),
            "total_cached_entries": len(self._store)
        }


# Global singleton cache instance
copilot_cache = CopilotCache()
