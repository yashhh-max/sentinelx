"""
Hierarchical Context Stack and Scope Tracker for Multi-Vendor CLI Parsers.
Maintains state across line blocks (e.g., line vty, interface, system services, firewall filters).
"""

from typing import List, Optional
from pydantic import BaseModel


class ContextFrame(BaseModel):
    """Context state frame representing an active configuration hierarchy level."""
    name: str
    start_line: int
    indent_level: int


class ContextTracker:
    """Manages active configuration block context stack."""

    def __init__(self):
        self.stack: List[ContextFrame] = []

    def push(self, name: str, start_line: int, indent_level: int = 0):
        self.stack.append(ContextFrame(name=name, start_line=start_line, indent_level=indent_level))

    def pop(self) -> Optional[ContextFrame]:
        if self.stack:
            return self.stack.pop()
        return None

    def clear(self):
        self.stack.clear()

    @property
    def current(self) -> Optional[str]:
        if self.stack:
            return self.stack[-1].name
        return None

    def is_in(self, prefix: str) -> bool:
        prefix_clean = prefix.lower()
        return any(prefix_clean in frame.name.lower() for frame in self.stack)

    def current_start_line(self) -> int:
        if self.stack:
            return self.stack[-1].start_line
        return 1
