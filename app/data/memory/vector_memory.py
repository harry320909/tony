# app/data/memory/vector_memory.py
from __future__ import annotations

from typing import List, Dict, Any, Tuple
import numpy as np

from app.ai.llm.ollama_client import OllamaClient


class VectorMemory:
    """
    Stores embeddings for semantic recall.

    Structure:
    - Each entry: { "text": ..., "embedding": [...] }
    """

    def __init__(self, llm: OllamaClient) -> None:
        self.llm = llm
        self.entries: List[Dict[str, Any]] = []

    def add(self, text: str) -> None:
        embedding = self.llm.embed(text)
        self.entries.append({"text": text, "embedding": embedding})

    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        query_vec = np.array(self.llm.embed(query))

        scored = []
        for entry in self.entries:
            vec = np.array(entry["embedding"])
            score = float(np.dot(query_vec, vec) / (np.linalg.norm(query_vec) * np.linalg.norm(vec)))
            scored.append((entry["text"], score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def get_all(self) -> List[Dict[str, Any]]:
        return list(self.entries)

    def clear(self) -> None:
        self.entries.clear()
