from .settings import AppSettings, LLMSettings

PROJECT_ROOT = __import__('pathlib').Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SHORT_TERM_MEMORY = DATA_DIR / "short_term_memory.json"
LONG_TERM_MEMORY = DATA_DIR / "long_term_memory.json"

DEFAULT_OLLAMA_URL = "http://localhost:11434"
DEFAULT_OLLAMA_MODEL = "llama3"

WAKE_WORDS = ["tony", "hola tony", "hey tony"]
EXIT_COMMANDS = ["exit", "stop", "quit", "salir", "goodbye", "adiós", "adios"]

VOICE_STOP_PHRASES = ["stop listening", "enough", "basta"]

LANGUAGE_MAP = {
    "en": "English",
    "es": "Spanish",
}

__all__ = [
    "AppSettings",
    "LLMSettings",
    "PROJECT_ROOT",
    "DATA_DIR",
    "SHORT_TERM_MEMORY",
    "LONG_TERM_MEMORY",
    "DEFAULT_OLLAMA_URL",
    "DEFAULT_OLLAMA_MODEL",
    "WAKE_WORDS",
    "EXIT_COMMANDS",
    "VOICE_STOP_PHRASES",
    "LANGUAGE_MAP",
]
