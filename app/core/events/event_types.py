# app/core/events/event_types.py
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Dict, Optional
import uuid
import time


class EventCategory(Enum):
    SYSTEM = auto()
    ASSISTANT = auto()
    USER = auto()
    PIPELINE = auto()
    MEMORY = auto()
    TOOL = auto()
    ERROR = auto()
    DIAGNOSTIC = auto()


class EventType(Enum):
    # System lifecycle
    SYSTEM_STARTED = auto()
    SYSTEM_SHUTDOWN = auto()
    SYSTEM_HEALTH_CHECK = auto()

    # Assistant loop / orchestration
    ASSISTANT_TURN_STARTED = auto()
    ASSISTANT_TURN_COMPLETED = auto()
    COMMAND_RECEIVED = auto()
    ACTION_DISPATCHED = auto()
    ACTION_COMPLETED = auto()

    # User interaction
    USER_INPUT_RECEIVED = auto()
    USER_VOICE_STARTED = auto()
    USER_VOICE_ENDED = auto()
    USER_UI_CONTEXT_CHANGED = auto()

    # Pipelines
    COMMAND_PIPELINE_STEP = auto()
    ACTION_PIPELINE_STEP = auto()
    VOICE_PIPELINE_STEP = auto()

    # Memory
    MEMORY_WRITE = auto()
    MEMORY_READ = auto()
    MEMORY_INDEX_UPDATE = auto()

    # Tools
    TOOL_INVOKED = auto()
    TOOL_COMPLETED = auto()
    TOOL_FAILED = auto()

    # Errors / diagnostics
    ERROR_RAISED = auto()
    WARNING_RAISED = auto()
    METRIC_RECORDED = auto()
    LOG_MESSAGE = auto()


@dataclass(frozen=True)
class Event:
    """
    Core event object passed through the event bus.

    - `type`: semantic type of the event (EventType)
    - `category`: high-level grouping (EventCategory)
    - `payload`: arbitrary structured data
    - `source`: string identifier of the emitter (e.g. 'assistant_loop', 'voice_pipeline')
    - `timestamp`: unix timestamp in seconds
    - `event_id`: unique identifier for tracing
    """
    type: EventType
    category: EventCategory
    payload: Dict[str, Any] = field(default_factory=dict)
    source: Optional[str] = None
    timestamp: float = field(default_factory=time.time)
    event_id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def get(self, key: str, default: Any = None) -> Any:
        return self.payload.get(key, default)

    def with_additional_payload(self, extra: Dict[str, Any]) -> "Event":
        merged = {**self.payload, **extra}
        return Event(
            type=self.type,
            category=self.category,
            payload=merged,
            source=self.source,
            timestamp=self.timestamp,
            event_id=self.event_id,
        )
