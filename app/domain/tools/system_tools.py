# app/domain/tools/system_tools.py
from __future__ import annotations

import os
import platform
from typing import Dict, Any

from .base_tool import BaseTool


class SystemInfoTool(BaseTool):
    name = "system.info"
    description = "Returns basic system information"

    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "python_version": platform.python_version(),
            "cwd": os.getcwd(),
        }


class FileExistsTool(BaseTool):
    name = "system.file_exists"
    description = "Checks if a file exists"

    def validate(self, args: Dict[str, Any]) -> None:
        if "path" not in args:
            raise ValueError("Missing required argument: path")

    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        path = args["path"]
        return {"exists": os.path.exists(path)}
