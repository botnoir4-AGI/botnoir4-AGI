import json
import re
from incubator import UmbraInkubator

# --- TEMPLATE ANTI-GAGAL (HARDCODED) ---
# Kode ini ditulis manual, jadi spasinya PASTI benar.
SCRIPT_ANALISA = """
import os
import requests
import sys

print("[*] MODE: Hardcoded Analysis (Safe Mode)")
target = "raw_intel.txt"
output = "FINAL_REPORT.txt"

if not os.path.exists(target):
    print(f"[!] File {target} tidak ditemukan. Membuat dummy...")
    with open(target, 'w') as f: f.write("Ini adalah data dummy keamanan siber.")

# Baca File
with open(target, 'r', encoding='utf-8') as f:
    data = f.read()

print(f"[*] Mengirim {len(data)} karakter ke AI...")

# Panggil AI hanya untuk mikir (Bukan coding)
payload = {
    "model": "dolphin-llama3",
    "prompt": "Rangkum data ini menjadi 3 tren ancaman siber dalam bahasa Indonesia:\\n\\n" + data[:2000],
    "stream": False
}

try:
    r = requests.post("http://localhost:11434/api/generate", json=payload, timeout=120)
    hasil = r.json().get('response', 'Gagal mendapatkan respon.')
    
    # Simpan
    with open(output, 'w', encoding='utf-8') as f_out:
        f_out.write("LAPORAN INTELIJEN UMBRA\\n=======================\\n" + hasil)
        
    print("-" * 30)
    print(hasil)
    print("-" * 30)
    print(f"[SUCCESS] Laporan tersimpan di: {output}")
except Exception as e:
    print(f"[ERROR] Koneksi Ollama gagal: {e}")
"""

class UmbraCortex:
    def __init__(self):
        self.brain = UmbraInkubator()

    def process(self, user_input):
        ui = user_input.lower()
        
        # --- LOGIC HYBRID ---
        # 1. Jika user minta "analisa", JANGAN SURUH AI CODING.
        # Langsung kasih script yang sudah pasti benar.
        if "analisa" in ui or "analyze" in ui:
            return SCRIPT_ANALISA
            
        # 2. Jika user minta lainnya, baru suruh AI mikir codingnya
        print("[*] Unrecognized command, engaging Generative Coding...")
        return self.brain.mutate(user_input)