import requests
import json

def run():
    url = "http://localhost:11434/api/generate"
    payload = {"model": "UMBRA", "prompt": "DATA: [isi log & knowledge]. Berikan 1 kode python murni untuk optimasi sistem.", "stream": False}
    
    response = requests.post(url, json=payload)
    data = response.json()
    
    with open('NEXT_STEP.py', 'w') as f:
        f.write(data['response'])