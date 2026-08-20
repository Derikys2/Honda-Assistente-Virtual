"""Implementações experimentais de reconhecimento de voz da Honda."""

from .text_normalizer import normalizar_texto
from .wake_mode import EstadoWakeMode, WakeModeController
from .wake_word import detectar_wake_word
from .whisper_recognizer import WhisperRecognizer

__all__ = [
    "EstadoWakeMode",
    "WakeModeController",
    "WhisperRecognizer",
    "detectar_wake_word",
    "normalizar_texto",
]
