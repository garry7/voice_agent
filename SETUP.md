# Voice Assistant — Quick Setup

## 1. Install Python Dependencies

```powershell
pip install -r requirements.txt
```

## 2. Install Tesseract OCR (Optional)

Only needed if you want to add screen-click features later.

- Download: https://github.com/UB-Mannheim/tesseract/wiki
- Run installer (check "Add to PATH")
- Restart terminal after install

## 3. Configure API Key

Edit `.env` (already exists with your OpenRouter key):

```bash
OPENAI_API_KEY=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
MODEL=openai/gpt-4o-mini
WAKE_WORD=jarvis
```

**Get a key if needed**: https://openrouter.ai/keys

## 4. Run

```powershell
python main.py
```

Say `"Hey Jarvis"` (or press SPACE if you set `WAKE_WORD=`) and speak.

Say `"exit"` to quit.

---

## Troubleshooting

**Mic not found** → `pip install sounddevice` or check Windows mic permissions

**No sound** → pyttsx3 uses system TTS; ensure volume is up

**API error** → check `OPENAI_API_KEY` is valid in .env; visit https://openrouter.ai/keys

**Import errors** → run from project directory: `cd C:\voice_agent` first
