# Kilo Configuration for Voice Screen Agent

## .kilo/command

Create file: `.kilo/command/voice_screen_agent.md`

```markdown
---
name: voice-agent
description: Start the voice-controlled screen automation agent
usage: |
  Run the voice screen agent. Hold SPACE to speak commands. Press CTRL+Q to exit.
examples:
  - python voice_screen_agent.py
  - python voice_screen_agent.py --debug
tags: [voice, automation, screen, ocr, windows]
---

Run the voice screen agent. Hold SPACE to speak commands. See README.md for setup.
```

## .kilo/agent

Create file: `.kilo/agent/voice_screen_agent.md` (optional, for specialized agent instructions)

```markdown
---
role: voice-automation-assistant
instructions: |
  You are assisting with a voice-controlled screen automation agent.
  Refer to voice_screen_agent.py for implementation details.
  Common issues: Tesseract not installed, VOSK model missing, microphone permissions.
---
```

## AGENTS.md (Project-level)

```markdown
# Project Agents

## voice-screen-agent
Run: `python voice_screen_agent.py`

Description: Voice-controlled desktop automation using OCR and speech recognition.
Requires: Tesseract OCR, Python dependencies (requirements.txt), optional VOSK model.
Hotkey: SPACE (hold to speak), CTRL+Q (exit)

See README.md for full documentation, setup, and command reference.
```

## kilo.json

```json
{
  "version": "1.0",
  "description": "Voice Screen Agent for Windows",
  "commands": [
    {
      "name": "voice-agent",
      "command": "python voice_screen_agent.py",
      "description": "Start voice-controlled screen automation",
      "tags": ["voice", "automation", "ocr"]
    }
  ]
}
```
