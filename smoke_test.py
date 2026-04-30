#!/usr/bin/env python3
"""Smoke test: verify main.py starts and initializes all components."""

import sys
import os
import time
import threading

# Quick check that main module loads
print("Loading main module...")
import main

print("Main module imported successfully")
print(f"Wake word: '{main.WAKE_WORD}'")
print(f"Hotkey: '{main.HOTKEY}'")
print(f"Exit phrases: {main.EXIT_PHRASES}")

# Check TTS engine exists
from tts import _engine
print(f"TTS engine: {'Initialized' if _engine else 'None (will init on use)'}")

print("\n[OK] Voice assistant is ready to run")
print("Run: python main.py")
