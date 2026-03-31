# app/core/di/injector.py
from __future__ import annotations

from typing import Any
from .container import Container


class Injector:
    """
    Thin wrapper around the DI container to make injection explicit and readable.
    """

    def __init__(self, container: Container) -> None:
        self._container = container

    def get(self, key: str) -> Any:
        return self._container.resolve(key)

    def __call__(self, key: str) -> Any:
        return self._container.resolve(key)
