# app/core/di/container.py
from __future__ import annotations

from typing import Any, Callable, Dict, Type, Optional


class DependencyNotFound(Exception):
    pass


class Container:
    def __init__(self):
        self._singletons = {}
        self._factories = {}

    def has(self, key: str) -> bool:
        return key in self._singletons or key in self._factories

    # Registration API

    def register_singleton(self, key: str, instance: Any) -> None:
        self._singletons[key] = instance

    def register_factory(self, key: str, factory: Callable[[], Any]) -> None:
        self._factories[key] = factory

    # Resolution API

    def resolve(self, key: str) -> Any:
        if key in self._singletons:
            return self._singletons[key]

        if key in self._factories:
            instance = self._factories[key]()
            return instance

        raise DependencyNotFound(f"Dependency '{key}' not found in container")

    # Convenience

    def override(self, key: str, instance: Any) -> None:
        """
        Useful for tests or runtime overrides.
        """
        self._singletons[key] = instance

    def clear(self) -> None:
        self._singletons.clear()
        self._factories.clear()
