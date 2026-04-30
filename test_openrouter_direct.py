#!/usr/bin/env python3
"""Direct test of OpenRouter with proper headers using requests library."""

import os
from dotenv import load_dotenv
import requests

load_dotenv(override=True)
api_key = os.environ.get("OPENAI_API_KEY", "")

print("Testing OpenRouter with direct HTTP requests...")
print(f"Key: sk-or...{api_key[-10:]}")
print()

# Headers required by OpenRouter
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost:3000",  # Required by some OpenRouter setups
    "X-Title": "Voice Agent Test"
}

# Test chat completion
print("[Test] POST /chat/completions")
payload = {
    "model": "gpt-3.5-turbo",
    "messages": [{"role": "user", "content": "Say: OK"}],
    "max_tokens": 10
}

try:
    r = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers=headers,
        json=payload,
        timeout=15
    )
    print(f"Status: {r.status_code}")
    print(f"Response: {r.text[:500]}")
except Exception as e:
    print(f"Error: {e}")
