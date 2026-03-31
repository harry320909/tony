# app/core/di/providers.py
from __future__ import annotations

from typing import Callable

from .container import Container
from app.core.events.event_bus import EventBus
from app.core.events.event_dispatcher import EventDispatcher

# Import the new tools
from app.domain.tools.app_launcher_tools import (
    FindInstalledAppsTool,
    OpenApplicationTool,
)


def app_launcher_tools_factory():
    """
    Factory that returns instances of the app-launcher tools.
    These will be injected into the ToolExecutor.
    """
    return {
        "find_installed_apps": FindInstalledAppsTool(),
        "open_application": OpenApplicationTool(),
    }


def register_core_services(container: Container) -> None:
    """
    Registers all foundational services used across the system.
    """

    # Event Bus (singleton)
    event_bus = EventBus()
    container.register_singleton("event_bus", event_bus)

    # Event Dispatcher (factory)
    def dispatcher_factory() -> EventDispatcher:
        return EventDispatcher(event_bus=container.resolve("event_bus"))

    container.register_factory("event_dispatcher", dispatcher_factory)


def build_container() -> Container:
    """
    Creates and initializes the DI container with all core services.
    """
    container = Container()

    # Register core services first
    register_core_services(container)

    # Register app launcher tools
    container.register_factory("app_launcher_tools", app_launcher_tools_factory)

    return container

