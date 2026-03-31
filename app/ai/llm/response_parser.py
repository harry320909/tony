# app/ai/llm/response_parser.py
from __future__ import annotations

import json
from typing import Dict, Any, Optional


class ResponseParser:
    """
    Parses LLM responses into structured actions.

    Expected LLM output format:
    {
        "type": "message" | "tool_call",
        "content": "...",
        "tool": {
            "name": "...",
            "args": {...}
        }
    }
    """

    def parse(self, text: str) -> Dict[str, Any]:
        text = text.strip()

        # Try JSON first
        try:
            data = json.loads(text)
            if isinstance(data, dict):
                return data
        except Exception:
            pass

        # Fallback: treat as plain message
        return {
            "type": "message",
            "content": text,
            "tool": None,
        }

    def extract_tool_call(self, parsed: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        if parsed.get("type") != "tool_call":
            return None
        return parsed.get("tool")
