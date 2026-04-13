import requests
import json

class UmbraInkubator:
    def __init__(self, model="dolphin-llama3"):
        self.url = "http://localhost:11434/api/generate"
        self.model = model

    def mutate(self, prompt):
        system_prompt = (
            "You are a Senior Python Engineer. Write ONLY executable code. "
            "Assign variables before use. Output ONLY code, no text."
        )
        payload = {
            "model": self.model,
            "prompt": f"{system_prompt}\n\nTask: {prompt}\n\nPython Code:",
            "stream": False,
            "options": {"temperature": 0.1}
        }
        try:
            response = requests.post(self.url, json=payload, timeout=60)
            return response.json().get('response', '')
        except Exception as e:
            return f"print('Ollama Error: {e}')"