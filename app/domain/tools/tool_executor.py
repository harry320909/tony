# app/domain/tools/tool_executor.py
from __future__ import annotations

from typing import Any, Dict, Optional

from app.domain.tools.tool_registry import ToolRegistry
from app.core.di.container import Container


class ToolExecutor:
    """
    Executes tools requested by the agent.
    Loads tools from the ToolRegistry and from DI-injected tool factories.
    """

    def __init__(self, container: Container) -> None:
        self.container = container
        self.registry = ToolRegistry()

        # Load DI-provided tools (like app launcher tools)
        self.external_tools: Dict[str, Any] = {}
        if container.has("app_launcher_tools"):
            self.external_tools.update(container.resolve("app_launcher_tools"))

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------
    def execute(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a tool by name with the given arguments.
        """

        # 1. Check DI-provided tools first (app launcher tools)
        if name in self.external_tools:
            tool = self.external_tools[name]
            return tool.execute(args)

        # 2. Otherwise, check registry tools
        tool = self.registry.get_tool(name)
        if tool is None:
            return {
                "success": False,
                "error": f"Tool '{name}' not found."
            }

        return tool.execute(args)
