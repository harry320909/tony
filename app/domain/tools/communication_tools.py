# app/domain/tools/communication_tools.py
from __future__ import annotations

from typing import Dict, Any

from .base_tool import BaseTool


class PrintMessageTool(BaseTool):
    name = "comm.print"
    description = "Prints a message to stdout"

    def validate(self, args: Dict[str, Any]) -> None:
        if "message" not in args:
            raise ValueError("Missing required argument: message")

    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        message = args["message"]
        print(message)
        return {"printed": True}


class LogMessageTool(BaseTool):
    name = "comm.log"
    description = "Logs a message to a file"

    def validate(self, args: Dict[str, Any]) -> None:
        if "message" not in args:
            raise ValueError("Missing required argument: message")
        if "path" not in args:
            raise ValueError("Missing required argument: path")

    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        message = args["message"]
        path = args["path"]

        with open(path, "a", encoding="utf-8") as f:
            f.write(message + "\n")

        return {"logged": True, "path": path}
