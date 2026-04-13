import os
import sys
import requests
import json
import time


# --- UMBRA STRATEGIC UNIT ---
def run_analysis():
    target_file = "raw_intel.txt"
    output_file = "FINAL_REPORT.txt"
    print(f"[*] Accessing: {target_file}")
    if not os.path.exists(target_file):
        print(f"[!] Error: {target_file} missing.")
        return
    with open(target_file, 'r', encoding='utf-8') as f:
        data = f.read()
    print("[*] Processing with Cognitive Core...")
    payload = {"model": "dolphin-llama3", "prompt": "Summarize 3 trends from this list: " + data[:1500], "stream": False}
    try:
        r = requests.post("http://localhost:11434/api/generate", json=payload, timeout=60)
        report = r.json().get('response', 'Empty')
        with open(output_file, 'w', encoding='utf-8') as f_out:
            f_out.write("UMBRA FINAL REPORT\n" + "="*20 + "\n" + report)
        print("-" * 30 + "\nRESULT FOUND:\n" + report + "\n" + "-" * 30)
        print(f"[SUCCESS] Finality reached: {output_file}")
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    run_analysis()
