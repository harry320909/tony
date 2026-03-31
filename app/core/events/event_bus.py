# app/core/events/event_bus.py
from __future__ import annotations

from collections import defaultdict
from threading import RLock
from typing import Callable, Dict, List, Optional, Protocol, Any

from .event_types import Event, EventType, EventCategory


class EventHandler(Protocol):
    def __call__(self, event: Event) -> None:
        ...


class EventBus:
    """
    Thread-safe, in-process pub/sub event bus.

    - Subscribe by EventType, EventCategory, or wildcard.
    - Handlers are simple callables taking a single Event.
    - No assumptions about async; orchestration layer can wrap if needed.
    """

    def __init__(self) -> None:
        self._lock = RLock()
        self._by_type: Dict[EventType, List[EventHandler]] = defaultdict(list)
        self._by_category: Dict[EventCategory, List[EventHandler]] = defaultdict(list)
        self._wildcard_handlers: List[EventHandler] = []

    # Subscription API

    def subscribe_type(self, event_type: EventType, handler: EventHandler) -> None:
        with self._lock:
            if handler not in self._by_type[event_type]:
                self._by_type[event_type].append(handler)

    def unsubscribe_type(self, event_type: EventType, handler: EventHandler) -> None:
        with self._lock:
            if handler in self._by_type[event_type]:
                self._by_type[event_type].remove(handler)

    def subscribe_category(self, category: EventCategory, handler: EventHandler) -> None:
        with self._lock:
            if handler not in self._by_category[category]:
                self._by_category[category].append(handler)

    def unsubscribe_category(self, category: EventCategory, handler: EventHandler) -> None:
        with self._lock:
            if handler in self._by_category[category]:
                self._by_category[category].remove(handler)

    def subscribe_all(self, handler: EventHandler) -> None:
        with self._lock:
            if handler not in self._wildcard_handlers:
                self._wildcard_handlers.append(handler)

    def unsubscribe_all(self, handler: EventHandler) -> None:
        with self._lock:
            if handler in self._wildcard_handlers:
                self._wildcard_handlers.remove(handler)

    # Publish API

    def publish(self, event: Event) -> None:
        """
        Synchronously dispatches the event to all matching handlers.
        Orchestration layer can wrap this in a queue/executor if async is desired.
        """
        handlers: List[EventHandler] = []

        with self._lock:
            handlers.extend(self._by_type.get(event.type, []))
            handlers.extend(self._by_category.get(event.category, []))
            handlers.extend(self._wildcard_handlers)

        # Call outside lock to avoid handler-induced deadlocks
        for handler in handlers:
            try:
                handler(event)
            except Exception:
                # Intentionally minimal: higher-level logging/monitoring can subscribe
                # to ERROR_RAISED events and handle details.
                # Avoid raising from handlers to keep bus robust.
                pass

    # Convenience helpers

    def emit(
        self,
        event_type: EventType,
        category: EventCategory,
        payload: Optional[Dict[str, Any]] = None,
        source: Optional[str] = None,
    ) -> Event:
        event = Event(
            type=event_type,
            category=category,
            payload=payload or {},
            source=source,
        )
        self.publish(event)
        return event
