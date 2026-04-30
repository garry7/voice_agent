"""
Configuration for Voice Assistant.
Edit these values to customize behavior.
"""

import os
from dotenv import load_dotenv

# Load .env file (override=True ensures values from .env take precedence)
load_dotenv(override=True)

# --- API Keys ---
OPENROUTER_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()  # Supports both OpenAI and OpenRouter keys

# --- Model Selection ---
# For OpenRouter: "openai/gpt-4o-mini", "anthropic/claude-3-haiku", "meta-llama/llama-3.1-8b-instruct:free"
# For OpenAI: "gpt-4o-mini", "gpt-3.5-turbo"
MODEL = os.getenv("MODEL", "openai/gpt-4o-mini")

# --- System Prompt ---
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are a helpful voice assistant. Keep responses short, clear, and conversational. Max 2 sentences."
)

# --- STT Settings ---
LISTEN_TIMEOUT = 5  # seconds to wait for speech
PHRASE_TIME_LIMIT = 10  # max recording length
AMBIENT_NOISE_DURATION = 1  # seconds to adjust for ambient noise

# --- TTS Settings ---
TTS_RATE = 180  # words per minute
TTS_VOLUME = 1.0  # 0.0 to 1.0

# --- Assistant Behavior ---
WAKE_WORD = "jarvis"  # set to None to disable wake word, requires hotkey mode instead
EXIT_PHRASES = {"exit", "quit", "stop", "goodbye", "bye"}
HOTKEY = "space"  # used if WAKE_WORD is None

# --- Logging ---
LOG_LEVEL = "INFO"
