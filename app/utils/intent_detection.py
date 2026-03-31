# app/utils/intent_detection.py
from __future__ import annotations
import re
from typing import List, Dict

from app.config import WAKE_WORDS, EXIT_COMMANDS


def normalize_text(text: str) -> str:
    return re.sub(r"[^\w\sáéíóúñüÁÉÍÓÚÑÜ]", "", text.lower()).strip()


def contains_wake_word(text: str) -> bool:
    snippet = normalize_text(text)
    for w in WAKE_WORDS:
        if w.lower() in snippet:
            return True
    return False


def is_exit_command(text: str) -> bool:
    snippet = normalize_text(text)
    for cmd in EXIT_COMMANDS:
        if cmd in snippet:
            return True
    return False


def split_command_text(text: str) -> List[str]:
    # naive multi-command split for 'and', ',' and Spanish 'y'
    normalized = re.sub(r"\s+", " ", text.strip())
    # keep known phrases together
    parts = re.split(r"(?:,|\band\b|\by\b|\by\b)", normalized, flags=re.IGNORECASE)
    return [p.strip() for p in parts if p.strip()]


def detect_intent(text: str) -> Dict[str, str]:
    snippet = normalize_text(text)

    if "open" in snippet or "abrir" in snippet:
        return {"intent": "open_application", "target": text}
    if "search" in snippet or "buscar" in snippet:
        return {"intent": "web_search", "target": text}
    if "volume" in snippet or "sonido" in snippet or "sube" in snippet or "baja" in snippet:
        return {"intent": "system_control", "target": text}
    if is_exit_command(snippet):
        return {"intent": "exit", "target": text}

    return {"intent": "chat", "target": text}
