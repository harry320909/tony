# app/ai/llm/prompt_manager.py
from __future__ import annotations

from typing import List, Dict, Any

from app.domain.tools.tool_registry import ToolRegistry
from app.core.di.container import Container


class PromptManager:
    """
    Builds the full prompt sent to the LLM, including:
    - System instructions
    - Conversation history
    - Tool descriptions (registry + DI tools)
    """

    def __init__(self, container: Container) -> None:
        self.container = container
        self.tool_registry = ToolRegistry()

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------
    def build_prompt(
        self,
        messages: List[Dict[str, str]],
    ) -> Dict[str, Any]:
        """
        Build the final prompt payload for the LLM.
        """

        system_prompt = self._build_system_prompt()
        tool_descriptions = self._build_tool_descriptions()

        # Ollama expects:
        # {
        #   "model": "...",
        #   "messages": [...],
        #   "tools": [...]
        # }
        return {
            "system": system_prompt,
            "messages": messages,
            "tools": tool_descriptions,
        }

    # ---------------------------------------------------------
    # System Prompt
    # ---------------------------------------------------------
    def _build_system_prompt(self) -> str:
        """
        Core identity + behavior instructions for Tony.
        You can expand this as needed.
        """
        return (
            "You are Tony, a local, privacy‑first AI assistant. "
            "You can think, plan, use tools, and take actions. "
            "When a tool is appropriate, call it using the tool schema. "
            "If multiple tools could work, choose the most relevant one. "
            "If the user asks to open an application, interpret their intent "
            "and use the system.open_application tool."
        )

    # ---------------------------------------------------------
    # Tool Descriptions
    # ---------------------------------------------------------
    def _build_tool_descriptions(self) -> List[Dict[str, Any]]:
        """
        Collect tool metadata from:
        - ToolRegistry (system, web, communication tools)
        - DI-injected tools (like app launcher tools)
        """

        tools: List[Dict[str, Any]] = []

        # 1. Tools from registry
        for t in self.tool_registry.list_tools():
            tools.append(
                {
                    "name": t["name"],
                    "description": t["description"],
                    "parameters": t["parameters"],
                }
            )

        # 2. DI tools (app launcher tools)
        if self.container.has("app_launcher_tools"):
            for name, tool in self.container.resolve("app_launcher_tools").items():
                tools.append(
                    {
                        "name": name,
                        "description": tool.description,
                        "parameters": tool.parameters,
                    }
                )

        return tools
