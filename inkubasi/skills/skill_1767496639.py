# INTENT: ANALYZE_DATA

import requests, sys, os
filename = "Analisa file raw_intel.txt dan temukan 3 tren ancaman siber lalu simpan ke FINAL_REPORT.txt"
outfile = "out.txt"
print(f"[*] Reading Intelligence: {filename}...")
if not os.path.exists(filename): sys.exit("[!] File not found.")
with open(filename, 'r', encoding='utf-8') as f: content = f.read()
if len(content) < 10: sys.exit("[!] Data too short.")

print("[*] Sending to Cognitive Core for Cyber Threat Analysis...")
prompt = f"Analyze these news titles and identify 3 potential cyber threat trends. Be concise.\n\n{content[:3000]}\n\nREPORT:"
payload = {
    "model": "dolphin-llama3", "prompt": prompt, "stream": False, "options": {"temperature": 0.3}
}
try:
    res = requests.post("http://localhost:11434/api/generate", json=payload, timeout=60)
    summary = res.json().get('response', '').strip()
    
    # --- FIX: TULIS KE FILE ---
    with open(outfile, 'w', encoding='utf-8') as f_out:
        f_out.write("UMBRA FINAL INTELLIGENCE REPORT\n")
        f_out.write("="*30 + "\n")
        f_out.write(summary)
    
    print("-" * 40 + "\n   REPORT GENERATED SUCCESSFULLY\n" + "-" * 40)
    print(f"[+] Results saved to: {outfile}")
    print(summary)
except Exception as e: print(f"[ERROR] {e}")
