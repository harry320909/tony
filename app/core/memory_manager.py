# app/core/memory_manager.py
from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any

from app.config import DATA_DIR, SHORT_TERM_MEMORY, LONG_TERM_MEMORY


@dataclass
class MemoryManager:
    short_term: List[Dict[str, Any]] = field(default_factory=list)
    long_term: List[Dict[str, Any]] = field(default_factory=list)

    def __post_init__(self) -> None:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.load_short_term()
        self.load_long_term()

    def load_short_term(self) -> None:
        try:
            if SHORT_TERM_MEMORY.exists():
                with SHORT_TERM_MEMORY.open("r", encoding="utf-8") as f:
                    self.short_term = json.load(f)
        except Exception:
            self.short_term = []

    def save_short_term(self) -> None:
        with SHORT_TERM_MEMORY.open("w", encoding="utf-8") as f:
            json.dump(self.short_term, f, ensure_ascii=False, indent=2)

    def append_short_term(self, role: str, text: str) -> None:
        self.short_term.append({"role": role, "text": text})
        self.save_short_term()

    def load_long_term(self) -> None:
        try:
            if LONG_TERM_MEMORY.exists():
                with LONG_TERM_MEMORY.open("r", encoding="utf-8") as f:
                    self.long_term = json.load(f)
        except Exception:
            self.long_term = []

    def save_long_term(self) -> None:
        with LONG_TERM_MEMORY.open("w", encoding="utf-8") as f:
            json.dump(self.long_term, f, ensure_ascii=False, indent=2)

    def append_long_term(self, note: str) -> None:
        self.long_term.append({"note": note})
        self.save_long_term()
