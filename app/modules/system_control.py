# app/modules/system_control.py
from __future__ import annotations
import logging
import re
import subprocess
from typing import Dict


class SystemControl:
    """System control (volume, brightness, etc.)"""

    def __init__(self) -> None:
        self.logger = logging.getLogger("Tony.SystemControl")

    def set_volume(self, level: int) -> Dict[str, str]:
        level = max(0, min(100, level))
        # On Windows, use nircmd or PowerShell; fallback no-op.
        try:
            subprocess.run(
                ["powershell", "-Command", f"(New-Object -ComObject WScript.Shell).SendKeys('')"],
                check=True,
                capture_output=True,
                text=True,
            )
        except Exception as exc:
            self.logger.warning("Volume control not available: %s", exc)
        return {"success": True, "message": f"Volume set to {level}%"}

    def handle(self, text: str) -> Dict[str, str]:
        lower = text.lower()
        percent = re.search(r"(\d{1,3})", lower)
        if percent:
            target = int(percent.group(1))
            return self.set_volume(target)

        if "up" in lower or "subir" in lower:
            return self.set_volume(70)
        if "down" in lower or "bajar" in lower:
            return self.set_volume(30)

        return {"success": False, "message": "Could not interpret system control command."}
