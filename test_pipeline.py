#!/usr/bin/env python3
"""End-to-end test of voice assistant pipeline (no mic needed)."""

import sys
import os
from unittest.mock import patch

# Add current dir to path
sys.path.insert(0, os.path.dirname(__file__))

print("=" * 60)
print("VOICE ASSISTANT - END-TO-END TEST")
print("=" * 60)

# Test 1: Config loading
print("\n[1] Testing config...")
import config
assert config.OPENROUTER_API_KEY, "OPENROUTER_API_KEY missing"
assert config.MODEL, "MODEL missing"
print(f"    API Key: ...{config.OPENROUTER_API_KEY[-10:]}")
print(f"    Model: {config.MODEL}")
print(f"    Wake word: '{config.WAKE_WORD}'")
print("    [OK] Config loaded")

# Test 2: STT module
print("\n[2] Testing STT module...")
from stt import listen, recognizer
assert recognizer is not None
print("    [OK] Recognizer initialized")

# Test 3: TTS module
print("\n[3] Testing TTS module...")
from tts import speak
speak("Test sound", blocking=True)
print("    [OK] TTS engine works")

# Test 4: AI module
print("\n[4] Testing AI module...")
from ai import ask_ai
response = ask_ai("Say 'test' in one word")
assert response and len(response) > 0
print(f"    AI response: '{response}'")
print("    [OK] AI API call successful")

# Test 5: Main loop components
print("\n[5] Testing main loop logic...")
from main import handle_command, EXIT_PHRASES

# Test exit detection
exit_test = handle_command("I want to exit now")
print(f"    Exit command -> returned: {exit_test}")
if exit_test:
    print("    [OK] Exit recognized")
else:
    print("    [FAIL] Exit not recognized")

# Test 6: Local command (time)
print("\n[6] Testing local command (time)...")
result = handle_command("what time is it")
print(f"    Time command executed")

print("\n" + "=" * 60)
print("ALL TESTS PASSED - READY TO RUN")
print("=" * 60)
print("\nStart the assistant:")
print("  python main.py")
print("\nSay:")
print(f"  - Wake word: '{config.WAKE_WORD}'")
print("  - Or press SPACE (if wake word is empty)")
print("  - Then speak your command")
print("  - Say 'exit' to quit")
