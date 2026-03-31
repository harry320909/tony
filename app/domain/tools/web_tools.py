# app/domain/tools/web_tools.py
from __future__ import annotations

import requests
from typing import Dict, Any

from .base_tool import BaseTool


class HttpGetTool(BaseTool):
    name = "web.http_get"
    description = "Performs an HTTP GET request"

    def validate(self, args: Dict[str, Any]) -> None:
        if "url" not in args:
            raise ValueError("Missing required argument: url")

    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        url = args["url"]
        params = args.get("params", {})

        response = requests.get(url, params=params, timeout=10)
        return {
            "status": response.status_code,
            "headers": dict(response.headers),
            "text": response.text,
        }


class HttpPostTool(BaseTool):
    name = "web.http_post"
    description = "Performs an HTTP POST request"

    def validate(self, args: Dict[str, Any]) -> None:
        if "url" not in args:
            raise ValueError("Missing required argument: url")

    def run(self, args: Dict[str, Any]) -> Dict[str, Any]:
        url = args["url"]
        data = args.get("data", {})

        response = requests.post(url, json=data, timeout=10)
        return {
            "status": response.status_code,
            "headers": dict(response.headers),
            "text": response.text,
        }
