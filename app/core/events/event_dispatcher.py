# app/core/events/event_dispatcher.py
from __future__ import annotations

from typing import Any, Dict


class EventDispatcher:
    """
    Central event dispatcher.
    All event hooks are optional — if nothing listens, they do nothing.
    """

    def __init__(self, event_bus=None) -> None:
        self.event_bus = event_bus

    # -------------------------
    # Assistant lifecycle events
    # -------------------------
    def assistant_turn_started(self, turn_id: str, data: Dict[str, Any]) -> None:
        pass

    def assistant_turn_completed(self, turn_id: str, data: Dict[str, Any]) -> None:
        pass

    # -------------------------
    # Tool events
    # -------------------------
    def tool_started(self, name: str, args: Dict[str, Any]) -> None:
        pass

    def tool_completed(self, name: str, result: Any) -> None:
        pass

    # -------------------------
    # LLM events (required by ollama_client)
    # -------------------------
    def llm_request_started(self, data: Dict[str, Any]) -> None:
        pass

    def llm_chunk_received(self, chunk: Dict[str, Any]) -> None:
        pass

    def llm_request_completed(self, data: Dict[str, Any]) -> None:
        pass
