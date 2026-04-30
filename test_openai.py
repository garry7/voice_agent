from voice_screen_agent import client, OPENAI_API_KEY, parse_intent_openai
import json
import os

print("=" * 60)
print("OPENAI API KEY CHECK")
print("=" * 60)
print(f"API Key (masked): sk-...{OPENAI_API_KEY[-10:]}")
print(f"Client initialized: {client is not None}")
print(f"OPENAI_AVAILABLE: {__import__('voice_screen_agent').OPENAI_AVAILABLE}")
print()

if client:
    print("Testing OpenAI API with a simple intent parse...")
    test_transcript = "open notepad"
    try:
        result = parse_intent_openai(test_transcript)
        print(f"Input: '{test_transcript}'")
        print(f"Result type: {result.get('type')}")
        if result.get('type') == 'openai':
            parsed = result.get('parsed', {})
            print(f"Parsed action: {parsed.get('action')}")
            print(f"Parsed target: {parsed.get('target')}")
            print("\n[OK] OpenAI API is WORKING")
        else:
            print(f"\n[INFO] Result: {json.dumps(result, indent=2)}")
            print("[WARN] OpenAI did not return parsed intent")
    except Exception as e:
        print(f"\n[ERROR] OpenAI exception: {e}")
        print("Check your API key and internet connection.")
else:
    print("[FAIL] OpenAI client is NOT initialized")
    print("Check OPENAI_API_KEY in .env file")

print("\n" + "=" * 60)
print("ENVIRONMENT STATUS")
print("=" * 60)
print(f"OPENAI_API_KEY set: {bool(OPENAI_API_KEY)}")
print(f"OPENAI_API_KEY starts with 'sk': {OPENAI_API_KEY.startswith('sk-') if OPENAI_API_KEY else False}")
