from __future__ import annotations

from typing import List, Dict, Any

from PySide6.QtCore import QObject, Signal

from app.core.events.event_bus import EventBus
from app.core.events.event_types import EventType, EventCategory
from app.orchestration.assistant_loop import AssistantLoop


class AssistantViewModel(QObject):
    message_added = Signal(str, str)   # role, message

    def __init__(self, assistant_loop: AssistantLoop, event_bus: EventBus):
        super().__init__()
        self.assistant_loop = assistant_loop
        self.event_bus = event_bus
        self.messages: List[tuple[str, str]] = []

        # Listen for assistant responses
        self.event_bus.subscribe_type(
            EventType.ASSISTANT_TURN_COMPLETED,
            self._on_assistant_response
        )

    # ---------------------------------------------------------
    # Called by the UI
    # ---------------------------------------------------------
    def on_user_input(self, text: str) -> None:
        if not text.strip():
            return

        # Add user message to UI
        self.messages.append(("user", text))
        self.message_added.emit("user", text)

        # Send to assistant loop
        self.assistant_loop.process_input(text)

    # ---------------------------------------------------------
    # Internal event handler
    # ---------------------------------------------------------
    def _on_assistant_response(self, event) -> None:
        """
        Called when the assistant finishes a turn.
        Event payload contains: {"result": {...}}
        """
        result = event.payload.get("result")
        if not result:
            return

        if result["type"] == "message":
            content = result["content"]

        elif result["type"] == "tool_result":
            content = str(result["result"])

        else:
            return

        # Add assistant message to UI
        self.messages.append(("assistant", content))
        self.message_added.emit("assistant", content)
