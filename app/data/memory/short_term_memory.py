# app/data/memory/short_term_memory.py
from __future__ import annotations

from typing import List, Dict, Any


class ShortTermMemory:
    """
    Stores recent conversational items.

    - Fast, in‑RAM
    - Automatically prunes old entries
    """

    def __init__(self, max_items: int = 20) -> None:
        self.max_items = max_items
        self.items: List[Dict[str, Any]] = []

    def add(self, entry: Dict[str, Any]) -> None:
        self.items.append(entry)
        if len(self.items) > self.max_items:
            self.items.pop(0)

    def get_all(self) -> List[Dict[str, Any]]:
        return list(self.items)

    def clear(self) -> None:
        self.items.clear()
