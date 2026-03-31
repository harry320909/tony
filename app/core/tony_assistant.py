# app/core/tony_assistant.py
from __future__ import annotations
import logging
from typing import List

from app.ai.llm.ollama_client import OllamaClient
from app.core.memory_manager import MemoryManager
from app.core.voice_engine import VoiceEngine
from app.core.phone_bridge import PhoneBridge
from app.modules.system_control import SystemControl
from app.modules.web_search import WebSearch
from app.modules.researcher import Researcher
import importlib
from app.utils.intent_detection import (
    contains_wake_word,
    is_exit_command,
    split_command_text,
    detect_intent,
)


class TonyAssistant:
    """Main Tony assistant state and loop."""

    def __init__(self, llm: OllamaClient, voice_mode: bool = False, phone_mode: bool = False) -> None:
        self.logger = logging.getLogger("Tony.Assistant")
        self.voice_mode = voice_mode
        self.phone_mode = phone_mode
        self.llm = llm
        self.memory = MemoryManager()
        self.voice = VoiceEngine() if voice_mode else None
        self.phone_bridge = PhoneBridge() if phone_mode else None

        if self.phone_bridge:
            try:
                self.phone_bridge.start()
            except Exception as exc:
                self.logger.error("Phone bridge start failed: %s", exc)

        app_launcher_cls = None
        try:
            app_launcher_module = importlib.import_module("app.modules.app_launcher")
            app_launcher_cls = getattr(app_launcher_module, "AppLauncher", None)
        except Exception as exc:
            self.logger.error("Failed to import app launcher module: %s", exc)

        self.app_launcher = app_launcher_cls(llm) if app_launcher_cls else None
        self.system = SystemControl()
        self.web = WebSearch()
        self.researcher = Researcher(llm)

        self.active = False
        self.conversation_history: List[str] = []

    def _speak(self, message: str) -> None:
        self.memory.append_short_term("assistant", message)
        self.conversation_history.append(f"assistant: {message}")

        if self.voice_mode and self.voice:
            self.voice.speak(message)

        print(f"Tony: {message}")

    def _remember(self, user_text: str, response_text: str) -> None:
        self.memory.append_short_term("user", user_text)
        self.memory.append_short_term("assistant", response_text)

        if len(self.memory.short_term) > 100:
            self.memory.short_term = self.memory.short_term[-100:]
            self.memory.save_short_term()

    def _extract_command(self, text: str) -> str:
        return text.strip().lower()

    def run(self) -> None:
        bridge_url = ""
        if self.phone_bridge and hasattr(self.phone_bridge, 'public_url') and self.phone_bridge.public_url:
            bridge_url = self.phone_bridge.public_url
        elif self.phone_bridge:
            bridge_url = f"http://{self.phone_bridge.host}:{self.phone_bridge.port}"

        greeting = "Hello, I am Tony. Say 'Tony' to activate me."
        if self.phone_mode and bridge_url:
            greeting += f" Open {bridge_url} on your phone and press Start to stream mic/camera."
            print(f"\n🔗 Phone bridge URL: {bridge_url}")
            print("📱 Open this URL on your phone and press Start to connect mic/camera\n")

        self._speak(greeting if not self.active else "Back in listening mode.")
        while True:
            raw = None

            if self.phone_mode and self.phone_bridge:
                raw = self.phone_bridge.get_next_command(timeout=0.2)
                if raw:
                    print(f"(phone) {raw}")

            if not raw and self.voice_mode and self.voice:
                raw = self.voice.listen()
                if raw:
                    print(f"(heard) {raw}")

            if not raw and not self.voice_mode:
                try:
                    raw = input("You: ").strip()
                except EOFError:
                    self._speak("Input stream closed. Shutting down.")
                    break
                except KeyboardInterrupt:
                    self._speak("Keyboard interrupt detected. Shutting down.")
                    break

            if not raw:
                continue

            if not self.active:
                if contains_wake_word(raw):
                    # Activate upon wake word; keep command text after wake word if present.
                    normalized = raw.strip()
                    self.active = True
                    self._speak("Yes? I am listening.")

                    # Remove wake word and punctuation, then process remaining text on same turn.
                    cleaned = normalized
                    for wake in ["Tony", "tony", "Hola Tony", "hola tony", "Hey Tony", "hey tony"]:
                        if cleaned.lower().startswith(wake.lower()):
                            cleaned = cleaned[len(wake):].strip(':,;- ').strip()
                            break

                    if cleaned:
                        raw = cleaned
                    else:
                        continue

                else:
                    print("(waiting for wake word 'Tony')")
                    continue

            if is_exit_command(raw):
                self._speak("Goodbye, see you later.")
                break

            commands = split_command_text(raw)
            for command in commands:
                self._process_command(command)

    def _process_command(self, command: str) -> None:
        intent = detect_intent(command)
        if intent["intent"] == "exit":
            self._speak("Received exit command, shutting down.")
            raise SystemExit(0)

        if intent["intent"] == "open_application":
            if not self.app_launcher:
                self._speak("App launcher module is unavailable.")
                return

            app_name = self.app_launcher.suggest_app_name(command)
            candidates = self.app_launcher.find_candidates(app_name)
            if not candidates:
                self._speak(f"I could not find application for '{app_name}'.")
                return

            if len(candidates) > 1:
                candidate_list = ", ".join([c.get("display_name", c.get("name", "")) for c in candidates[:4]])
                self._speak(f"I found multiple matches: {candidate_list}. Launching best match.")

            result = self.app_launcher.launch(app_name)
            if result.get("success"):
                self._speak(f"Opened {app_name}.")
            else:
                self._speak(f"Failed to open {app_name}: {result.get('reason', 'unknown')}.")

            self._remember(command, result.get("reason", "opened"))
            return

        if intent["intent"] == "web_search":
            query = command
            result = self.web.search(query)
            if result.get("success"):
                self._speak(f"Opened browser with search for: {query}.")
            else:
                self._speak(f"Could not search web: {result.get('error')}")
            self._remember(command, str(result))
            return

        if intent["intent"] == "system_control":
            result = self.system.handle(command)
            if result.get("success"):
                self._speak(result.get("message", "Done."))
            else:
                self._speak("I could not adjust system settings.")
            self._remember(command, result.get("message", ""))
            return

        # default chat
        response = self.researcher.answer(command)
        self._speak(response)
        self._remember(command, response)
