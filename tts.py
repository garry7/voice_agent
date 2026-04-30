"""
Text-to-Speech module using pyttsx3.
Runs speech in a separate thread to avoid blocking.
"""

import pyttsx3
import threading
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Initialize engine (once)
_engine = None
_engine_lock = threading.Lock()


def _init_engine() -> Optional[pyttsx3.Engine]:
    """Initialize TTS engine with error handling."""
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 180)
        engine.setProperty('volume', 1.0)
        return engine
    except Exception as e:
        logger.error(f"TTS init failed: {e}")
        return None


def speak(text: str, blocking: bool = False) -> None:
    """
    Speak text aloud.
    
    Args:
        text: Text to speak
        blocking: If True, waits for speech to finish; if False, runs in background thread
    """
    def _speak_thread():
        with _engine_lock:
            engine = _init_engine() if _engine is None else _engine
            if engine:
                try:
                    engine.say(text)
                    engine.runAndWait()
                except Exception as e:
                    logger.error(f"TTS error: {e}")
    
    if blocking:
        _speak_thread()
    else:
        thread = threading.Thread(target=_speak_thread, daemon=True)
        thread.start()
