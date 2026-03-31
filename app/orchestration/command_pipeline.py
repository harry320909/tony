# app/orchestration/command_pipeline.py
from __future__ import annotations

from typing import Dict, Any


class CommandPipeline:
    """
    Converts raw user input into structured commands.

    Example output:
    {
        "type": "text",
        "content": "hello"
    }
    """

    def process(self, text: str) -> Dict[str, Any]:
        text = text.strip()

        if not text:
            return {"type": "empty"}

        return {
            "type": "text",
            "content": text,
        }
