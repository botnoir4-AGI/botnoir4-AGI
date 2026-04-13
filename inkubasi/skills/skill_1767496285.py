# INTENT: ANALYZE_DATA

import requests, sys, os
filename = "Analisa file raw_intel.txt dan temukan 3 tren ancaman siber lalu simpan ke FINAL_REPORT.txt"
print(f"[*] Reading Intelligence: {filename}...")
if not os.path.exists(filename): sys.exit("[!] File not found.")
with open(filename, 'r', encoding='utf-8') as f: content = f.read()
if len(content) < 10: sys.exit("[!] Data too short.")

print("[*] Sending to Cognitive Core...")
# Kirim balik ke AI untuk diringkas
prompt = f"Summarize this data into key points:\n\n{content[:3000]}\n\nREPORT:"
payload = {
    "model": "dolphin-llama3", "prompt": prompt, "stream": False, "options": {"temperature": 0.3}
}
try:
    res = requests.post("http://localhost:11434/api/generate", json=payload)
    print("-" * 40 + "\nUMBRA INTELLIGENCE REPORT\n" + "-" * 40)
    print(res.json().get('response', '').strip())
except Exception as e: print(e)
