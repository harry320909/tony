# app/config.py
from __future__ import annotations
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data"
SHORT_TERM_MEMORY = DATA_DIR / "short_term_memory.json"
LONG_TERM_MEMORY = DATA_DIR / "long_term_memory.json"

DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "llama3:latest"

WAKE_WORDS = ["tony", "hola tony", "hey tony"]
EXIT_COMMANDS = ["exit", "stop", "quit", "salir", "goodbye", "adiós", "adios"]

VOICE_STOP_PHRASES = ["stop listening", "enough", "basta"]

LANGUAGE_MAP = {
    "en": "English",
    "es": "Spanish",
}
