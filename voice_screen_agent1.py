"""
voice_screen_agent.py
Prototype voice-controlled screen-aware agent for Windows.

Features:
- Hold F8 to speak (change HOTKEY)
- Offline STT via VOSK if you installed model; otherwise uses Google STT via SpeechRecognition
- Screen OCR using pytesseract to locate visible text on screen and click it
- Safe allowlist and confirmation for destructive commands
- Optional OpenAI LLM intent parsing (set OPENAI_API_KEY env var to enable)
"""

import os
import time
import shlex
import json
import logging
import subprocess
from typing import Optional, Dict, Any

import speech_recognition as sr
import pyttsx3
import pyautogui
import keyboard
from PIL import Image
import pytesseract
import cv2
import numpy as np

# Optional modules
try:
    from vosk import Model, KaldiRecognizer
    VOSK_AVAILABLE = True
except Exception:
    VOSK_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except Exception:
    OPENAI_AVAILABLE = False

# ===== Config =====
HOTKEY = "f8"             # hold-to-talk hotkey
VOSK_MODEL_PATH = "models/vosk-model-small-en-us-0.15"  # if you downloaded a model
SILENCE_TIMEOUT = 1.0
LISTEN_TIMEOUT = 8
LOGFILE = "voice_agent.log"
CONFIRM_FOR = {"delete", "format", "shutdown",
               "restart", "erase"}  # require confirmation
ALLOWED_COMMANDS = {
    # basic mapped commands: phrase -> function name (see handlers below)
    "open notepad": "open_notepad",
    "open calculator": "open_calc",
    "screenshot": "take_screenshot",
    "volume up": "volume_up",
    "volume down": "volume_down",
    "close window": "close_active_window",
    "lock screen": "lock_screen",
}
# Optionally set OPENAI_API_KEY environment variable for LLM parsing
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", None)
if OPENAI_API_KEY and OPENAI_AVAILABLE:
    openai.api_key = OPENAI_API_KEY

# TTS setup
tts = pyttsx3.init()


def speak(text: str):
    logging.info("TTS: " + text)
    tts.say(text)
    tts.runAndWait()


# Logging
logging.basicConfig(filename=LOGFILE, level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s")
logging.info("Agent started")

# Recognizer
recognizer = sr.Recognizer()
mic = sr.Microphone()

# VOSK model (optional offline STT)
vosk_model = None
if VOSK_AVAILABLE and os.path.isdir(VOSK_MODEL_PATH):
    try:
        vosk_model = Model(VOSK_MODEL_PATH)
        logging.info("VOSK model loaded for offline STT.")
    except Exception as e:
        logging.warning("Failed to load VOSK model: " + str(e))
        vosk_model = None

# ===== Helpers: screen OCR and UI actions =====


def screenshot_pil() -> Image.Image:
    return pyautogui.screenshot()


def find_text_on_screen(text: str, threshold=0.6) -> Optional[Dict[str, int]]:
    """
    Use pytesseract to find text occurrences on screen.
    Returns bounding box dict: {'left','top','width','height'} of first match or None.
    """
    img = screenshot_pil()
    open_cv_image = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
    # pytesseract DataFrame-like output
    data = pytesseract.image_to_data(
        open_cv_image, output_type=pytesseract.Output.DICT)
    n_boxes = len(data['level'])
    for i in range(n_boxes):
        word = str(data['text'][i]).strip().lower()
        if not word:
            continue
        if text.lower() in word or word in text.lower():
            (x, y, w, h) = (data['left'][i], data['top']
                            [i], data['width'][i], data['height'][i])
            logging.info(f"Found text '{data['text'][i]}' at {(x, y, w, h)}")
            return {'left': x, 'top': y, 'width': w, 'height': h}
    return None


def click_box(box: Dict[str, int]):
    cx = box['left'] + box['width']//2
    cy = box['top'] + box['height']//2
    pyautogui.moveTo(cx, cy, duration=0.2)
    pyautogui.click()
    logging.info(f"Clicked at {(cx, cy)}")

# ===== Action Handlers (only these run) =====


def open_notepad(args=None):
    subprocess.Popen(["notepad.exe"])
    speak("Opening Notepad.")


def open_calc(args=None):
    subprocess.Popen(["calc.exe"])
    speak("Opening Calculator.")


def take_screenshot(args=None):
    path = f"screenshot_{int(time.time())}.png"
    img = screenshot_pil()
    img.save(path)
    speak(f"Saved screenshot as {path}")
    logging.info("Screenshot saved: " + path)


def volume_up(args=None):
    pyautogui.press("volumeup")
    speak("Volume up.")


def volume_down(args=None):
    pyautogui.press("volumedown")
    speak("Volume down.")


def close_active_window(args=None):
    pyautogui.hotkey('alt', 'f4')
    speak("Closing active window.")


def lock_screen(args=None):
    subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"])
    speak("Locking screen.")


# Map handler names to functions
HANDLERS = {
    "open_notepad": open_notepad,
    "open_calc": open_calc,
    "take_screenshot": take_screenshot,
    "volume_up": volume_up,
    "volume_down": volume_down,
    "close_active_window": close_active_window,
    "lock_screen": lock_screen,
}

# ===== STT (VOSK offline fallback) =====


def transcribe_vosk(timeout=LISTEN_TIMEOUT) -> str:
    if not vosk_model:
        return ""
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        audio = recognizer.listen(
            source, phrase_time_limit=timeout, timeout=timeout)
        # Convert audio data to bytes for VOSK
        rec = KaldiRecognizer(vosk_model, source.SAMPLE_RATE)
        raw = audio.get_raw_data(convert_rate=16000, convert_width=2)
        if rec.AcceptWaveform(raw):
            result = rec.Result()
            j = json.loads(result)
            text = j.get("text", "")
            return text
        else:
            partial = rec.PartialResult()
            try:
                j = json.loads(rec.FinalResult())
                return j.get("text", "")
            except Exception:
                return ""

# ===== Recognize (main) =====


def transcribe() -> str:
    # Try VOSK offline first
    if vosk_model:
        try:
            text = transcribe_vosk()
            if text:
                logging.info("VOSK transcription: " + text)
                return text.lower()
        except Exception as e:
            logging.warning("VOSK error: " + str(e))
    # Fallback to SpeechRecognition Google (requires internet)
    with mic as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        audio = recognizer.listen(
            source, phrase_time_limit=LISTEN_TIMEOUT, timeout=LISTEN_TIMEOUT)
    try:
        text = recognizer.recognize_google(audio)
        logging.info("Google STT: " + text)
        return text.lower()
    except sr.UnknownValueError:
        logging.info("STT could not understand audio.")
        return ""
    except sr.RequestError as e:
        logging.error("STT request error: " + str(e))
        return ""

# ===== Intent parsing =====


def parse_intent_simple(transcript: str) -> Dict[str, Any]:
    """Simple rule-based parsing: detect allowlisted phrase or detect 'click X' and search screen for X"""
    intent = {"type": "unknown", "action": None,
              "target": None, "raw": transcript}
    if not transcript:
        return intent
    for phrase, handler_name in ALLOWED_COMMANDS.items():
        if phrase in transcript:
            intent["type"] = "handler"
            intent["action"] = handler_name
            return intent
    # click/search pattern
    if transcript.startswith("click ") or transcript.startswith("press "):
        target = transcript.split(" ", 1)[1]
        intent["type"] = "click_text"
        intent["target"] = target
        return intent
    if transcript.startswith("open "):
        # open app by name
        target = transcript.split(" ", 1)[1]
        intent["type"] = "open_generic"
        intent["target"] = target
        return intent
    # fallback: ask LLM if available
    if OPENAI_API_KEY and OPENAI_AVAILABLE:
        return parse_intent_openai(transcript)
    return intent


def parse_intent_openai(transcript: str) -> Dict[str, Any]:
    """
    Optional: call OpenAI to parse natural language to a small JSON intent.
    NOTE: This code will send user transcript to OpenAI � do not use for sensitive content unless you accept cloud usage.
    """
    prompt = (
        "You are an intent parser. Convert the user's voice command into a JSON with fields:\n"
        "action: one of [open, click_text, type, screenshot, volume_up, volume_down, close, lock, unknown]\n"
        "target: text to click or app to open\n"
        "confirm: yes/no if action is destructive\n\n"
        f"User: {transcript}\n\nReturn only JSON."
    )
    try:
        resp = openai.Completion.create(
            engine="text-davinci-003",
            prompt=prompt,
            max_tokens=120,
            temperature=0
        )
        text = resp.choices[0].text.strip()
        try:
            j = json.loads(text)
            return {"type": "openai", "parsed": j, "raw": transcript}
        except Exception:
            logging.warning("OpenAI parse failed to return JSON: " + text)
            return {"type": "unknown", "raw": transcript}
    except Exception as e:
        logging.error("OpenAI error: " + str(e))
        return {"type": "unknown", "raw": transcript}

# ===== Executor =====


def require_confirmation(transcript: str) -> bool:
    # simple check for dangerous keywords
    for k in CONFIRM_FOR:
        if k in transcript:
            return True
    return False


def execute_intent(intent: Dict[str, Any]):
    logging.info("Executing intent: " + str(intent))
    if intent["type"] == "handler":
        handler_name = intent.get("action")
        handler = HANDLERS.get(handler_name)
        if handler:
            if require_confirmation(intent.get("raw", "")):
                speak("This action is sensitive. Please say 'yes' to confirm.")
                # simple confirmation listen (blocking)
                ans = transcribe()
                if "yes" not in ans:
                    speak("Cancelled.")
                    return
            handler()
            return
    if intent["type"] == "click_text":
        target = intent.get("target")
        if not target:
            speak("I didn't get the target to click.")
            return
        box = find_text_on_screen(target)
        if not box:
            speak(f"Could not find '{target}' on screen.")
            return
        speak(f"Clicking {target}")
        click_box(box)
        return
    if intent["type"] == "open_generic":
        target = intent.get("target")
        # very limited generic open: common apps
        mapping = {
            "notepad": open_notepad,
            "calculator": open_calc,
            "calc": open_calc,
            "browser": lambda *_: subprocess.Popen(["start", "msedge"], shell=True)
        }
        for key, fn in mapping.items():
            if key in target:
                fn()
                return
        speak("I don't have a handler for that application. Try a specific command.")
        return
    if intent["type"] == "openai":
        parsed = intent.get("parsed", {})
        action = parsed.get("action")
        target = parsed.get("target")
        # map to existing handlers conservatively
        if action == "screenshot":
            take_screenshot()
            return
        if action == "click_text" and target:
            box = find_text_on_screen(target)
            if box:
                click_box(box)
                speak("Clicked.")
            else:
                speak("Couldn't find the target on screen.")
            return
    speak("Sorry, I couldn't handle that command.")

# ===== Main loop =====


def main_loop():
    speak("Agent ready. Hold F8 and speak.")
    try:
        while True:
            if keyboard.is_pressed(HOTKEY):
                speak("Listening")
                transcript = transcribe()
                logging.info("User said: " + str(transcript))
                if not transcript:
                    speak("I didn't catch that.")
                    time.sleep(0.2)
                    continue
                intent = parse_intent_simple(transcript)
                execute_intent(intent)
                # small debounce
                time.sleep(0.5)
            time.sleep(0.03)
    except KeyboardInterrupt:
        speak("Shutting down.")
        logging.info("Agent stopped by KeyboardInterrupt")


if __name__ == "__main__":
    main_loop()
