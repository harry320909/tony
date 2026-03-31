# app/data/memory/memory_indexer.py
from __future__ import annotations

from typing import Dict, Any, List

from .short_term_memory import ShortTermMemory
from .long_term_memory import LongTermMemory
from .vector_memory import VectorMemory


class MemoryIndexer:
    """
    Unified interface for all memory systems.

    Responsibilities:
    - Add items to appropriate memory
    - Retrieve context for LLM
    - Perform semantic search
    """

    def __init__(
        self,
        stm: ShortTermMemory,
        ltm: LongTermMemory,
        vm: VectorMemory,
    ) -> None:
        self.stm = stm
        self.ltm = ltm
        self.vm = vm

    # -----------------------------
    # Add memory
    # -----------------------------

    def add_short_term(self, entry: Dict[str, Any]) -> None:
        self.stm.add(entry)

    def add_long_term(self, entry: Dict[str, Any]) -> None:
        self.ltm.add(entry)

    def add_vector(self, text: str) -> None:
        self.vm.add(text)

    # -----------------------------
    # Retrieval
    # -----------------------------

    def get_context(self) -> Dict[str, Any]:
        return {
            "short_term": self.stm.get_all(),
            "long_term": self.ltm.get_all(),
        }

    def semantic_search(self, query: str, top_k: int = 5) -> List[Any]:
        return self.vm.search(query, top_k=top_k)

    # -----------------------------
    # Maintenance
    # -----------------------------

    def clear_all(self) -> None:
        self.stm.clear()
        self.ltm.clear()
        self.vm.clear()
