# app/core/voice_engine.py
from __future__ import annotations
import logging
import queue
import threading
from typing import Optional

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


class VoiceEngine:
    """Voice I/O: microphone input (speech->text), TTS output."""

    def __init__(self) -> None:
        self.logger = logging.getLogger("Tony.VoiceEngine")
        self.tts_engine = None
        self.recognizer = None
        self.microphone = None
        self._init_tts()
        self._init_stt()

    def _init_tts(self) -> None:
        if pyttsx3 is None:
            self.logger.warning("pyttsx3 is not installed; voice output disabled")
            return
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty("rate", 165)
            self.tts_engine.setProperty("volume", 0.9)
        except Exception as e:
            self.logger.error("Failed to initialize TTS: %s", e)
            self.tts_engine = None

    def _init_stt(self) -> None:
        if sr is None:
            self.logger.warning("speech_recognition is not installed; voice input disabled")
            return
        try:
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
        except Exception as e:
            self.logger.error("Failed to initialize STT microphone: %s", e)
            self.recognizer = None
            self.microphone = None

    def speak(self, text: str) -> None:
        if not self.tts_engine:
            self.logger.info("TTS skipped: %s", text)
            return
        try:
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        except Exception as e:
            self.logger.error("TTS failed: %s", e)

    def listen(self, timeout: int = 7, phrase_time_limit: int = 7) -> Optional[str]:
        if not self.recognizer or not self.microphone:
            self.logger.warning("STT unavailable")
            return None

        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
            try:
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
            except sr.WaitTimeoutError:
                self.logger.debug("STT listen timeout")
                return None

        try:
            text = self.recognizer.recognize_google(audio, language="en-US")
            return text
        except sr.UnknownValueError:
            self.logger.debug("STT could not understand audio")
            return None
        except sr.RequestError as e:
            self.logger.error("STT request failed: %s", e)
            return None
