# app/orchestration/action_pipeline.py
from __future__ import annotations

from typing import Dict, Any

from app.orchestration.assistant_loop import AssistantLoop


class ActionPipeline:
    """
    Takes structured commands and routes them to the correct subsystem.

    For now:
    - text → assistant loop
    """

    def __init__(self, assistant_loop: AssistantLoop) -> None:
        self.assistant_loop = assistant_loop

    def execute(self, command: Dict[str, Any]) -> Dict[str, Any]:
        ctype = command.get("type")

        if ctype == "text":
            return self.assistant_loop.process_input(command["content"])

        if ctype == "empty":
            return {"type": "noop"}

        return {"type": "error", "message": f"Unknown command type: {ctype}"}
