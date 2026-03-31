# app/modules/app_launcher.py
from __future__ import annotations
import json
import logging
from typing import Any, Dict, List, Optional

from app.ai.llm.ollama_client import OllamaClient
from app.domain.tools.app_launcher_tools import FindInstalledAppsTool, OpenApplicationTool


class AppLauncher:
    """LLM-driven application discovery and launcher."""

    def __init__(self, llm: OllamaClient) -> None:
        self.llm = llm
        self.logger = logging.getLogger("Tony.AppLauncher")
        self.find_tool = FindInstalledAppsTool()
        self.open_tool = OpenApplicationTool()

    def suggest_app_name(self, command: str) -> str:
        prompt = (
            "You are a desktop command interpreter for Windows applications. "
            "The user wants to open an app. Extract the executable name or app name in one word. "
            "Return only a JSON string {\"app_name\": \"...\"}.\n"
            f"User request: {command}"
        )
        response = self.llm.generate(prompt)

        # Attempt simple JSON parse first
        try:
            payload = json.loads(response.strip())
            if isinstance(payload, dict) and "app_name" in payload:
                return str(payload["app_name"]).strip()
        except Exception:
            pass

        # Fallback heuristics
        lower = command.lower()
        for candidate in ["chrome", "edge", "firefox", "word", "excel", "code", "spotify", "notepad"]:
            if candidate in lower:
                return candidate

        # Last resort use full normalized command
        return command

    def find_candidates(self, app_name: str, max_results: int = 5) -> List[Dict[str, str]]:
        result = self.find_tool.execute({"query": app_name, "max_results": max_results})
        return result.get("apps", []) if isinstance(result, dict) else []

    def launch(self, app_name: str, choose_index: Optional[int] = None) -> Dict[str, Any]:
        candidates = self.find_candidates(app_name, max_results=8)
        if not candidates:
            return {"success": False, "reason": f"No candidate apps found for '{app_name}'", "candidates": []}

        chosen = candidates[0] if choose_index is None else candidates[min(max(0, choose_index), len(candidates) - 1)]

        launch_result = self.open_tool.execute({"query": chosen.get("name", app_name), "max_candidates": 1})
        return {
            "success": launch_result.get("success", False),
            "query": app_name,
            "chosen": chosen,
            "results": candidates,
            "tool_result": launch_result,
        }
