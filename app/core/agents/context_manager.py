# app/core/agents/context_manager.py
from __future__ import annotations

from typing import Dict, Any, List


class ContextManager:
    """
    Maintains rolling conversational context.

    Stores:
    - User messages
    - Assistant messages
    - Tool results
    """

    def __init__(self, max_history: int = 10) -> None:
        self.max_history = max_history
        self.history: List[Dict[str, Any]] = []

    def add_user_message(self, text: str) -> None:
        self._add({"role": "user", "content": text})

    def add_assistant_message(self, text: str) -> None:
        self._add({"role": "assistant", "content": text})

    def add_tool_result(self, tool_name: str, result: Dict[str, Any]) -> None:
        self._add({"role": "tool", "tool": tool_name, "result": result})

    def _add(self, entry: Dict[str, Any]) -> None:
        self.history.append(entry)
        if len(self.history) > self.max_history:
            self.history.pop(0)

    def get_context(self) -> Dict[str, Any]:
        return {"history": self.history}
