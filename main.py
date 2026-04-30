"""
Main Voice Assistant - Clean Modular Architecture
Voice → STT → AI → TTS loop with wake word or hotkey activation.
"""

import logging
import sys
import time
import threading
import keyboard
from config import WAKE_WORD, HOTKEY, EXIT_PHRASES, LOG_LEVEL
from stt import listen
from tts import speak
from ai import ask_ai

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("voice_assistant.log", encoding='utf-8')
    ]
)
logger = logging.getLogger(__name__)

# Global stop event
stop_event = threading.Event()


def listen_for_wake_word() -> bool:
    """
    Listen continuously until wake word is detected.
    Returns True if wake word heard, False if error/timeout.
    """
    logger.info(f"👂 Waiting for wake word: '{WAKE_WORD}'" if WAKE_WORD else "👂 Waiting for hotkey")
    speak("Voice assistant ready", blocking=True)
    
    while not stop_event.is_set():
        if WAKE_WORD:
            # Continuous listening for wake word
            text = listen(timeout=3, phrase_limit=5)
            if text and WAKE_WORD in text:
                logger.info(f"Wake word detected: '{text}'")
                return True
        else:
            # Hotkey mode
            if keyboard.is_pressed(HOTKEY):
                # Debounce: wait for key release
                while keyboard.is_pressed(HOTKEY) and not stop_event.is_set():
                    time.sleep(0.01)
                return True
        
        time.sleep(0.1)  # prevent CPU spin
    
    return False


def listen_for_command() -> Optional[str]:
    """
    Listen for a command after wake word/hotkey.
    Returns transcribed text or None.
    """
    speak("Listening")
    text = listen(timeout=5, phrase_limit=10)
    
    if not text:
        speak("I didn't catch that")
        return None
    
    logger.info(f"Command: {text}")
    return text


def handle_command(command: str) -> bool:
    """
    Process a voice command.
    
    Args:
        command: Transcribed user text
        
    Returns:
        True if assistant should exit, False otherwise
    """
    # Check exit phrases
    if any(phrase in command for phrase in EXIT_PHRASES):
        speak("Goodbye")
        return True
    
    # Local/simple commands (fast, no AI)
    if "time" in command:
        from datetime import datetime
        now = datetime.now().strftime("%I:%M %p")
        speak(f"It's {now}")
        return False
    
    if "date" in command:
        from datetime import datetime
        today = datetime.now().strftime("%B %d, %Y")
        speak(f"Today is {today}")
        return False
    
    # Forward to AI for complex queries
    response = ask_ai(command)
    speak(response)
    return False


def run_assistant():
    """Main assistant loop."""
    logger.info("=" * 50)
    logger.info("Voice Assistant Starting")
    logger.info(f"Mode: {'Wake Word' if WAKE_WORD else 'Hotkey'} ({WAKE_WORD or HOTKEY})")
    logger.info("=" * 50)
    
    try:
        while not stop_event.is_set():
            # Step 1: Wait for activation (wake word or hotkey)
            activated = listen_for_wake_word()
            if not activated:
                continue
            if stop_event.is_set():
                break
            
            # Step 2: Listen for command
            command = listen_for_command()
            if not command:
                continue
            
            # Step 3: Handle command
            should_exit = handle_command(command)
            if should_exit:
                break
            
            # Small pause before next activation
            time.sleep(0.5)
            
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
    finally:
        stop_event.set()
        logger.info("Assistant stopped")


if __name__ == "__main__":
    run_assistant()
