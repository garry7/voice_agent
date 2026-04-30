"""
Speech-to-Text module using SpeechRecognition.
Provides stable, reliable voice capture with timeout handling.
"""

import speech_recognition as sr
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Global recognizer instance (reused)
recognizer = sr.Recognizer()


def listen(timeout: int = 5, phrase_limit: int = 10) -> Optional[str]:
    """
    Listen for a single voice command and transcribe it.
    
    Args:
        timeout: Maximum seconds to wait for speech to start
        phrase_limit: Maximum seconds to record
    
    Returns:
        Transcribed text (lowercase) or None if failed/timeout
    """
    try:
        with sr.Microphone() as source:
            logger.info(f"Adjusting for ambient noise ({timeout}s)...")
            recognizer.adjust_for_ambient_noise(source, duration=1)
            
            logger.info("Listening... (speak now)")
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_limit
            )
        
        # Use Google STT (reliable, requires internet)
        # For offline, replace with: recognize_sphinx(audio) or VOSK
        text = recognizer.recognize_google(audio)
        logger.info(f"Recognized: {text}")
        return text.lower()
        
    except sr.WaitTimeoutError:
        logger.debug("No speech detected within timeout")
        return None
    except sr.UnknownValueError:
        logger.info("Speech unintelligible")
        return None
    except sr.RequestError as e:
        logger.error(f"STT service error: {e}")
        return None
    except Exception as e:
        logger.error(f"Listen error: {e}")
        return None
