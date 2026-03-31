# app/domain/tools/app_launcher_tools.py
from __future__ import annotations

import os
import sys
import fnmatch
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Tuple

try:
    import winreg  # Windows registry
except ImportError:
    winreg = None

from app.domain.tools.base_tool import BaseTool


# ---------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------

_APP_CACHE: List[Dict[str, Any]] | None = None


def _is_windows() -> bool:
    return sys.platform.startswith("win")


def _normalize(name: str) -> str:
    return (
        name.lower()
        .replace(".exe", "")
        .replace(".lnk", "")
        .replace(".url", "")
        .replace("_", " ")
        .replace("-", " ")
        .strip()
    )


# ---------------------------------------------------------
# Scanning: Start Menu
# ---------------------------------------------------------

def _scan_start_menu() -> List[Dict[str, Any]]:
    if not _is_windows():
        return []

    results = []
    start_paths = [
        Path(os.environ.get("PROGRAMDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
        Path(os.environ.get("APPDATA", "")) / r"Microsoft\Windows\Start Menu\Programs",
    ]

    for base in start_paths:
        if not base.exists():
            continue

        for root, _, files in os.walk(base):
            for f in files:
                if not f.lower().endswith(".lnk"):
                    continue

                full = Path(root) / f
                results.append({
                    "name": _normalize(f),
                    "display_name": f,
                    "path": str(full),
                    "source": "start_menu",
                })

    return results


# ---------------------------------------------------------
# Scanning: Program Files
# ---------------------------------------------------------

def _scan_program_files() -> List[Dict[str, Any]]:
    if not _is_windows():
        return []

    results = []
    dirs = [
        Path(os.environ.get("PROGRAMFILES", "")),
        Path(os.environ.get("PROGRAMFILES(X86)", "")),
    ]

    for base in dirs:
        if not base.exists():
            continue

        for root, _, files in os.walk(base):
            for f in files:
                if not f.lower().endswith(".exe"):
                    continue

                full = Path(root) / f
                results.append({
                    "name": _normalize(f),
                    "display_name": f,
                    "path": str(full),
                    "source": "program_files",
                })

    return results


# ---------------------------------------------------------
# Scanning: Registry uninstall entries
# ---------------------------------------------------------

def _scan_registry() -> List[Dict[str, Any]]:
    if not (_is_windows() and winreg):
        return []

    results = []
    keys = [
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
    ]

    for hive, subkey in keys:
        try:
            with winreg.OpenKey(hive, subkey) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    try:
                        sk_name = winreg.EnumKey(key, i)
                        with winreg.OpenKey(key, sk_name) as sk:
                            try:
                                display, _ = winreg.QueryValueEx(sk, "DisplayName")
                            except OSError:
                                continue

                            try:
                                install_loc, _ = winreg.QueryValueEx(sk, "InstallLocation")
                            except OSError:
                                install_loc = ""

                            results.append({
                                "name": _normalize(display),
                                "display_name": display,
                                "path": install_loc,
                                "source": "registry",
                            })
                    except OSError:
                        continue
        except OSError:
            continue

    return results


# ---------------------------------------------------------
# Build index
# ---------------------------------------------------------

def _build_index(force: bool = False) -> List[Dict[str, Any]]:
    global _APP_CACHE

    if _APP_CACHE is not None and not force:
        return _APP_CACHE

    apps = []
    apps.extend(_scan_start_menu())
    apps.extend(_scan_program_files())
    apps.extend(_scan_registry())

    # Deduplicate
    seen = set()
    unique = []
    for app in apps:
        key = (app["name"], app["path"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(app)

    _APP_CACHE = unique
    return unique


# ---------------------------------------------------------
# Fuzzy matching
# ---------------------------------------------------------

def _score(query: str, candidate: str) -> int:
    q = _normalize(query)
    c = _normalize(candidate)

    score = 0
    if q == c:
        score += 100
    if q in c:
        score += 50
    if c in q:
        score += 30

    q_tokens = set(q.split())
    c_tokens = set(c.split())
    score += len(q_tokens & c_tokens) * 10

    return score


def _best_matches(query: str, apps: List[Dict[str, Any]], limit: int = 5) -> List[Dict[str, Any]]:
    scored = []
    for app in apps:
        s = _score(query, app["name"])
        if s > 0:
            scored.append((s, app))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [a for _, a in scored[:limit]]


# ---------------------------------------------------------
# Launching
# ---------------------------------------------------------

def _launch(path: str) -> bool:
    try:
        if not path:
            return False

        if os.path.isdir(path):
            os.startfile(path)
            return True

        if os.path.isfile(path):
            os.startfile(path)
            return True

        subprocess.Popen([path], shell=True)
        return True

    except Exception:
        return False


# ---------------------------------------------------------
# Tools
# ---------------------------------------------------------

class FindInstalledAppsTool(BaseTool):
    name = "system.find_installed_apps"
    description = "Scan the system for installed applications and return fuzzy-matched candidates."
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "max_results": {"type": "integer", "default": 5},
            "force_rebuild": {"type": "boolean", "default": False},
        },
        "required": ["query"],
    }

    def execute(self, args: Dict[str, Any]) -> Dict[str, Any]:
        query = args.get("query", "")
        max_results = args.get("max_results", 5)
        force = args.get("force_rebuild", False)

        apps = _build_index(force)
        matches = _best_matches(query, apps, max_results)

        return {
            "success": True,
            "query": query,
            "apps": matches,
        }

    # REQUIRED for BaseTool compatibility
    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return self.execute(args)


class OpenApplicationTool(BaseTool):
    name = "system.open_application"
    description = (
        "Interpret the user's intent, find the best matching installed application, "
        "and launch it. Uses fuzzy matching and system scanning."
    )
    parameters = {
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "max_candidates": {"type": "integer", "default": 5},
            "force_rebuild": {"type": "boolean", "default": False},
        },
        "required": ["query"],
    }

    def execute(self, args: Dict[str, Any]) -> Dict[str, Any]:
        query = args.get("query", "")
        max_candidates = args.get("max_candidates", 5)
        force = args.get("force_rebuild", False)

        apps = _build_index(force)
        candidates = _best_matches(query, apps, max_candidates)

        if not candidates:
            return {
                "success": False,
                "reason": f"No applications found matching '{query}'.",
            }

        chosen = candidates[0]
        launched = _launch(chosen["path"])

        return {
            "success": launched,
            "query": query,
            "chosen_app": chosen,
            "candidates": candidates,
            "reason": None if launched else f"Failed to launch: {chosen['path']}",
        }

    # REQUIRED for BaseTool compatibility
    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return self.execute(args)

