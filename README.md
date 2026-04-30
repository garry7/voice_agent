# Voice Assistant — Clean Modular Architecture

A production-ready voice-controlled assistant for Windows with **stable STT**, **OpenRouter/OpenAI integration**, and **clean modular code**.

## ✨ Features

- **Two activation modes**: Wake word (`"Hey Jarvis"`) OR hotkey (`SPACE`)
- **Direct STT→AI→TTS pipeline** — no broken intent parser
- **OpenRouter + OpenAI support** — auto-detects key type
- **Non-blocking TTS** — runs in background thread, no lag
- **Stable listening** — no infinite loops, proper timeouts
- **Clean separation** — easy to modify/upgrade each component
- **Graceful exit** — say "exit" or press hotkey combo

## 📁 Project Structure

```
voice_agent/
├── main.py          # Main loop, orchestration
├── config.py        # All configuration (API keys, model, prompts)
├── stt.py           # Speech-to-text (Google STT / VOSK fallback)
├── tts.py           # Text-to-speech (pyttsx3 with threading)
├── ai.py            # AI client (OpenRouter/OpenAI API)
├── .env             # Your secrets (API key, model choice)
├── requirements.txt # Python dependencies
├── README.md        # This file
└── voice_assistant.log  # Runtime logs
```

## 🚀 Quick Start

### 1. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 2. Install Tesseract OCR (optional, for click commands)

Only needed if you plan to use screen-click features (not used in basic assistant):

- Download: https://github.com/UB-Mannheim/tesseract/wiki
- Run installer, check "Add to PATH"

### 3. Configure API Key

Edit `.env` (or create from example):

```bash
# Required
OPENAI_API_KEY=sk-or-v1-your-openrouter-key-here

# Optional
MODEL=openai/gpt-4o-mini
WAKE_WORD=jarvis  # set blank to use hotkey instead
```

**Get a key**:
- **OpenRouter** (recommended, many models): https://openrouter.ai/keys
- **OpenAI** (direct): https://platform.openai.com/api-keys

### 4. Run the Assistant

```powershell
python main.py
```

You'll hear: *"Voice assistant ready"*

## 🎤 How to Use

### Activation

**Option A — Wake Word** (default)
```
Say: "Hey Jarvis" (or your configured WAKE_WORD)
```

**Option B — Hotkey** (set `WAKE_WORD=` blank in .env)
```
Press and hold SPACE, speak, release
```

### Commands

| Command | What it does |
|---------|--------------|
| "What time is it?" | Tells current time |
| "What's today's date?" | Tells date |
| "Exit" / "Stop" | Quits the assistant |
| ANYTHING ELSE | Goes to AI for smart response |

### Examples

```
User: "Hey Jarvis, what's the weather?"
AI:   "I don't have weather data. You can ask me general questions though."

User: "Tell me a joke"
AI:   "Why do programmers prefer dark mode? Because light attracts bugs."

User: "Open notepad"
AI:   "I can't control apps yet, but I can help with information."

User: "exit"
AI:   "Goodbye!"
```

## ⚙️ Configuration (`config.py`)

| Setting | Default | Description |
|---------|---------|-------------|
| `MODEL` | `openai/gpt-4o-mini` | AI model to use |
| `SYSTEM_PROMPT` | Short conversational | Instructs AI personality |
| `WAKE_WORD` | `jarvis` | Wake word (set empty for hotkey) |
| `HOTKEY` | `space` | Hotkey if wake word disabled |
| `EXIT_PHRASES` | `exit,quit,stop,goodbye` | Voice commands to quit |
| `TTS_RATE` | `180` | Speaking speed (words/min) |
| `LOG_LEVEL` | `INFO` | Verbosity: DEBUG, INFO, WARNING |

**Change model:**
```python
# For faster/cheaper:
MODEL = "openai/gpt-3.5-turbo"

# For best quality (costs more):
MODEL = "anthropic/claude-3-haiku"
```

## 🔧 Troubleshooting

### "No module named 'speech_recognition'"
```powershell
pip install -r requirements.txt
```

### Microphone not detected
```python
# Test mic
import speech_recognition as sr
print(sr.Microphone.list_microphone_names())
```

### TTS not working (no sound)
- Check system volume
- Ensure pyttsx3 drivers are installed (usually auto on Windows)
- Try: `python -c "import pyttsx3; e=pyttsx3.init(); e.say('test'); e.runAndWait()"`

### OpenAI/OpenRouter authentication error
1. Verify API key in `.env`
2. Check key hasn't expired (generate new at openrouter.ai/keys)
3. Ensure billing is set up (OpenRouter requires payment method even for free models)

### "Something went wrong with AI"
- Check internet connection
- Verify API quota on provider dashboard
- Check `voice_assistant.log` for detailed errors

### Module import errors (cannot find modules)
```powershell
# Ensure you're in the voice_agent directory
cd C:\voice_agent
python main.py
```

## 📝 Adding New Local Commands

Edit `main.py` → `handle_command()`:

```python
def handle_command(command: str) -> bool:
    # ... existing ...
    
    # Add custom local command
    if "my custom phrase" in command:
        speak("Here's my custom response")
        return False
    
    # ... rest ...
```

## 🔄 Extending with Screen Automation

Want to add "click button" functionality? The old code had OCR. To add it back cleanly:

1. Create `screenshot.py` with `find_text()` and `click_at()` functions
2. Import in `main.py`: `from screenshot import click_text`
3. Add handler:
   ```python
   if "click" in command:
       target = command.replace("click", "").strip()
       if click_text(target):
           speak(f"Clicked {target}")
       else:
           speak(f"Couldn't find {target}")
       return False
   ```

## 🧪 Testing Individual Components

```powershell
# Test STT only
python -c "from stt import listen; print(listen())"

# Test TTS only
python -c "from tts import speak; speak('Hello world')"

# Test AI only
python -c "from ai import ask_ai; print(ask_ai('Say hello'))"

# Test full pipeline
python main.py
```

## 📊 How It Works

```
┌─────────┐
│  User   │  "Hey Jarvis, what's 2+2?"
└────┬────┘
     │  (sound)
     ▼
┌─────────┐
│   STT   │  →  "what's 2+2"
└────┬────┘
     │  (text)
     ▼
┌─────────┐
│   AI    │  →  "Two plus two equals four."
└────┬────┘
     │  (text)
     ▼
┌─────────┐
│   TTS   │  →  *speaks aloud*
└─────────┘
```

## 🛠️ For Developers

### Adding Streaming Responses

Replace `ai.py` call with SSE endpoint from OpenRouter for real-time streaming.

### Adding Wake Word Detection (Porcupine)

Install `pvporcupine` and check for keyword continuously instead of using Google STT for wake detection.

### Adding Memory/Context

Modify `ai.py` to maintain a conversation history list and pass it in `messages` array.

## 📜 License

MIT — use at your own risk.

## 🙏 Credits

Built with:
- `speech_recognition` — audio capture
- `pyttsx3` — offline TTS
- `openai` / `openrouter` — LLM API
- `keyboard` — hotkey handling
- `python-dotenv` — config management

---

**Ready to go?** Run `python main.py` and say "Hey Jarvis"!
