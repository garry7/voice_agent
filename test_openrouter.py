#!/usr/bin/env python3
"""Test OpenRouter API key connectivity and quota."""

from openai import OpenAI, APIError, AuthenticationError, RateLimitError, BadRequestError
import os
from dotenv import load_dotenv
import sys

# Load .env
load_dotenv(override=True)
api_key = os.environ.get("OPENAI_API_KEY", "")

print("=" * 70)
print("OPENROUTER API KEY TEST")
print("=" * 70)
print(f"Key (masked): sk-or...{api_key[-10:]}")
print(f"Key length: {len(api_key)}")
print(f"Starts with 'sk-or-': {api_key.startswith('sk-or-')}")
print()

if not api_key.startswith("sk-or-"):
    print("[WARN] This doesn't look like an OpenRouter key")
    print("       OpenRouter keys typically start with 'sk-or-'")
    print()

# Initialize OpenRouter client
client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")
print("Client initialized with OpenRouter base URL")
print()

# Test 1: List models (free, low quota)
print("[Test 1] Listing available models...")
try:
    models = client.models.list()
    print(f"[OK] Connected! Available models: {len(models.data)}")
    # Show first few models
    for i, model in enumerate(models.data[:5]):
        print(f"   {i+1}. {model.id}")
except Exception as e:
    print(f"[FAIL] Model list failed: {e}")
    print("\nPossible causes:")
    print("  - Invalid API key")
    print("  - No internet connection")
    print("  - OpenRouter service down")
    print("  - Account suspended/blocked")
    sys.exit(1)

print()

# Test 2: Minimal chat completion (uses quota)
print("[Test 2] Testing chat completion...")
print("(Will consume a small amount of quota)")

test_models = [
    "gpt-3.5-turbo",
    "openai/gpt-3.5-turbo",
    "anthropic/claude-3-haiku-20240307",
    "meta-llama/llama-3.1-8b-instruct:free"
]

success = False
for model_name in test_models:
    print(f"\nTrying model: {model_name}")
    try:
        response = client.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": "Respond with only: OK"}],
            max_tokens=10,
            temperature=0
        )
        result = response.choices[0].message.content.strip()
        print(f"  [OK] Response: '{result}'")
        print(f"  Model used: {response.model}")
        if response.usage:
            print(f"  Usage: {response.usage.total_tokens} tokens")
        print(f"\n[SUCCESS] OpenRouter key is WORKING with model '{model_name}'")
        success = True
        break
    except RateLimitError as rle:
        print(f"  [QUOTA ERROR] {rle}")
        print("  Your account has insufficient credits/billing.")
        break
    except AuthenticationError:
        print(f"  [AUTH ERROR] Invalid API key")
        break
    except BadRequestError as bre:
        print(f"  [BAD REQUEST] {bre}")
        print("  Model may not be available on your plan.")
        continue
    except Exception as e:
        print(f"  [FAIL] {type(e).__name__}: {e}")
        continue

if not success:
    print("\n[FAIL] No tested model succeeded.")
    print("Check: https://openrouter.ai/models")
    print("Ensure your account has credits and model access.")
    sys.exit(1)
