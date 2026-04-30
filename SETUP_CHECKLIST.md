# SETUP CHECKLIST

## Required Dependencies

### 1. Python 3.10+ ✓
- [ ] Verify: `python --version` shows 3.10 or higher

### 2. Python Packages ✓
- [ ] Run: `pip install -r requirements.txt`
- [ ] Confirm all packages install without errors
- [ ] Key packages: speechrecognition, pyttsx3, pyautogui, keyboard, pytesseract, opencv-python, pillow, vosk

### 3. Tesseract OCR (MANDATORY) ⚠️
- [ ] Download from: https://github.com/UB-Mannheim/tesseract/wiki
- [ ] Run installer (select "Add to PATH")
- [ ] Verify: `tesseract --version` in new terminal
- [ ] If not in PATH, edit `voice_screen_agent.py` line ~117 to set full path

### 4. VOSK Model (Optional but Recommended)
- [ ] Run: `powershell -ExecutionPolicy Bypass -File setup.ps1`
- [ ] Verify: `models/vosk-model-small-en-us-0.15/am/` folder exists
- [ ] Model size: ~120MB extracted
- [ ] If skipped, agent uses Google STT (requires internet)

## Pre-Flight Checks

- [ ] Microphone connected and working
- [ ] No other apps using microphone exclusively
- [ ] Run agent in a test folder with write permissions (for screenshots/logs)

## Quick Test

```powershell
# First launch
python voice_screen_agent.py

# Expected output:
# [INFO] Agent starting...
# TTS: "Agent ready. Hold SPACE and speak."

# Hold SPACE and say: "open notepad"
# Expected: Notepad launches, voice confirms

# Press CTRL+Q to exit the agent
```

## Known Issues & Workarounds

| Issue | Cause | Fix |
|-------|-------|-----|
| "Tesseract not found" | Not installed or not in PATH | Install Tesseract, restart terminal, or set explicit path in code |
| No audio input | Mic blocked by another app | Close Discord/Teams/other voice apps |
| OCR fails on text | Text too small/low contrast | Increase font size, adjust screen brightness |
| Agent crashes on click | Fail-safe triggered | Move mouse away from screen corners |
| VOSK not loading | Model corrupted or wrong path | Delete models/ folder, re-run setup.ps1 |
| OpenAI errors | Invalid/missing API key | Remove OPENAI_API_KEY or set valid key |

## File Manifest

```
voice_agent/
├── voice_screen_agent.py      # Main agent (production) - 460 lines
├── voice_screen_agent1.py     # Original prototype (reference)
├── requirements.txt           # pip dependencies (10 packages)
├── setup.ps1                  # PowerShell setup script
├── setup.bat                  # Batch setup script (alternative)
├── README.md                  # Full documentation (~450 lines)
├── AGENTS.md                  # Kilo integration docs
├── SETUP_CHECKLIST.md         # This file
├── kilo.json                  # Kilo config
├── .kilo/
│   ├── command/
│   │   └── voice_screen_agent.md
│   └── agent/
│       └── voice_screen_agent.md
├── models/                    # Gitignored (large)
│   └── vosk-model-small-en-us-0.15/
├── voice_agent.log            # Runtime log (auto-created)
└── screenshot_*.png           # Screenshots (auto-created)
```

## Next Steps After Setup

1. **Test basic commands**:
   - "open notepad" → Notepad should launch
   - "screenshot" → File saved, voice confirmation
   - "volume up" → Volume increases

2. **Test OCR clicking**:
   - Open a webpage or app with visible button text
   - Say: `click [exact button text]`
   - Agent should find text and click center

3. **Optional: Enable OpenAI**:
   ```powershell
   $env:OPENAI_API_KEY="sk-..."
   python voice_screen_agent.py
   ```
   Try: "Take a screenshot", "Make it quieter", "Close this"

4. **Adjust configuration** (if needed):
   - Change `HOTKEY` if SPACE conflicts
   - Change `EXIT_KEY` or disable by setting to `None`
   - Increase `LISTEN_TIMEOUT` for longer phrases
   - Add custom commands to `ALLOWED_COMMANDS` dict

## Support

- Logs: Check `voice_agent.log` for errors
- GitHub Issues: Report bugs with log excerpts
- README.md: Full command reference and troubleshooting
