# INTENT: CHAT

import requests
question = "Apa fungsi utama AI Dolphin?"
print(f"[*] Chatting with Core...")
payload = {
    "model": "dolphin-llama3",
    "prompt": f"Jawab dengan singkat, padat, dan jelas dalam bahasa Indonesia.\nUser: {question}\nAssistant:",
    "stream": False
}
try:
    r = requests.post("http://localhost:11434/api/generate", json=payload)
    print(">> " + r.json().get('response', '').strip())
except Exception as e: print(e)
