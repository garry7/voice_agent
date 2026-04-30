# Read current file to see state
with open('voice_screen_agent.py', 'r') as f:
    lines = f.readlines()

# Find where TTS section starts and insert OpenAI config after it
for i, line in enumerate(lines):
    if '# ===== TTS Setup' in line:
        print(f"TTS section at line {i+1}")
    if 'def speak(' in line:
        print(f"speak() at line {i+1}")
