# app/data/memory/long_term_memory.py
from __future__ import annotations

import json
import os
from typing import List, Dict, Any


class LongTermMemory:
    """
    Persistent memory stored on disk.

    Stores:
    - Facts
    - Summaries
    - User preferences
    """

    def __init__(self, path: str = "data/long_term_memory.json") -> None:
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)

        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _load(self) -> List[Dict[str, Any]]:
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save(self, data: List[Dict[str, Any]]) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def add(self, entry: Dict[str, Any]) -> None:
        data = self._load()
        data.append(entry)
        self._save(data)

    def search(self, query: str) -> List[Dict[str, Any]]:
        data = self._load()
        return [item for item in data if query.lower() in str(item).lower()]

    def get_all(self) -> List[Dict[str, Any]]:
        return self._load()

    def clear(self) -> None:
        self._save([])
