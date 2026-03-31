# app/domain/tools/base_tool.py
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict


class ToolError(Exception):
    pass


class BaseTool(ABC):
    """
    Abstract base class for all tools.

    Tools:
    - Receive structured arguments
    - Perform an action
    - Return structured results
    """

    name: str = "base_tool"
    description: str = "Abstract tool"

    @abstractmethod
    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute the tool with structured arguments.
        Must return a structured dictionary.
        """
        raise NotImplementedError

    def validate(self, args: Dict[str, Any]) -> None:
        """
        Override if a tool requires argument validation.
        """
        pass
