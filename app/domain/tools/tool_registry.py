# app/domain/tools/tool_registry.py
from __future__ import annotations

from typing import Any, Dict, List, Optional, Type

from app.domain.tools.base_tool import BaseTool
from app.domain.tools import system_tools, web_tools, communication_tools
from app.domain.tools import app_launcher_tools


class ToolRegistry:
    """
    Central registry for all tools available to the assistant.

    It discovers tool classes from the tool modules and exposes:
    - get_tool(name): returns an instance of the tool by name
    - list_tools(): returns metadata for all registered tools
    - all_tool_classes: mapping of name -> tool class
    """

    def __init__(self) -> None:
        self._tool_classes: Dict[str, Type[BaseTool]] = {}
        self._register_from_module(system_tools)
        self._register_from_module(web_tools)
        self._register_from_module(communication_tools)
        self._register_from_module(app_launcher_tools)

    # -------------------------
    # Internal registration
    # -------------------------
    def _register_from_module(self, module: Any) -> None:
        """
        Discover all subclasses of BaseTool in the given module and register them
        by their `name` attribute.
        """
        for obj in vars(module).values():
            if not isinstance(obj, type):
                continue
            if not issubclass(obj, BaseTool):
                continue
            if obj is BaseTool:
                continue

            name = getattr(obj, "name", None)
            if not name or not isinstance(name, str):
                continue

            # Last one wins if duplicate names exist
            self._tool_classes[name] = obj

    # -------------------------
    # Public API
    # -------------------------
    def get_tool(self, name: str) -> Optional[BaseTool]:
        """
        Return a new instance of the tool with the given name, or None if not found.
        """
        cls = self._tool_classes.get(name)
        if cls is None:
            return None
        return cls()

    def list_tools(self) -> List[Dict[str, Any]]:
        """
        Return a list of metadata for all registered tools.
        Each entry includes: name, description, and parameters schema.
        """
        tools: List[Dict[str, Any]] = []
        for name, cls in self._tool_classes.items():
            description = getattr(cls, "description", "")
            parameters = getattr(cls, "parameters", {})
            tools.append(
                {
                    "name": name,
                    "description": description,
                    "parameters": parameters,
                }
            )
        return tools

    @property
    def all_tool_classes(self) -> Dict[str, Type[BaseTool]]:
        """
        Expose the raw mapping of tool name -> tool class.
        Useful for advanced integrations or custom executors.
        """
        return dict(self._tool_classes)
