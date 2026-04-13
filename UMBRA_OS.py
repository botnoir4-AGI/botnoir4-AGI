import pyperclip
import requests
import keyboard
import time
import sys

# === KONFIGURASI ===
NUC_URL = "http://10.189.106.250:11434/api/generate"
MODEL = "qwen2.5-coder:3b"
HOTKEY = 'ctrl+shift+u'

def panggil_umbra():
    try:
        # 1. Ambil teks dari clipboard
        teks_asal = pyperclip.paste().strip()
        
        if not teks_asal:
            print("(!) Clipboard kosong, tidak ada yang diproses.")
            return

        print(f"\n[*] Mengirim ke NUC ({len(teks_asal)} karakter)...")

        # 2. PROMPT DINAMIS (Agar AI tahu harus berbuat apa sesuai konteks)
        prompt = (
            "Identify the user intent and process this text accordingly. "
            "If it's a short idea: Expand it into a detailed paragraph. "
            "If it's broken grammar: Fix it. "
            "If it's code: Debug or complete it. "
            "If it's a question: Answer it. "
            "Always respond in the same language as the input (Default to Indonesian). "
            f"Input Text: {teks_asal}"
        )

        payload = {
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": 1000,
                "temperature": 0.7,
                "repeat_penalty": 1.2
            }
        }

        # 3. Request ke NUC dengan Timeout 1 menit
        response = requests.post(NUC_URL, json=payload, timeout=60)
        
        if response.status_code == 200:
            hasil = response.json().get('response', '').strip()
            
            if hasil:
                # 4. Simpan kembali ke Clipboard
                pyperclip.copy(hasil)
                print("[+] Berhasil! Hasil sudah siap di-Paste (Ctrl+V).")
            else:
                print("(!) NUC memberikan respon kosong.")
        else:
            print(f"(!) Error Server: Status Code {response.status_code}")

    except requests.exceptions.Timeout:
        print("(!) Error: NUC terlalu lama berpikir (Timeout).")
    except Exception as e:
        print(f"(!) Terjadi kesalahan: {e}")

# === MAIN LOOP ===
print(f"--- UMBRA OS AGENT ACTIVE ---")
print(f"Cara pakai:")
print(f"1. Copy teks apa saja (Ctrl+C)")
print(f"2. Tekan {HOTKEY}")
print(f"3. Tunggu notifikasi Selesai, lalu Paste (Ctrl+V)")
print(f"-------------------------------")

keyboard.add_hotkey(HOTKEY, panggil_umbra)

# Menjaga agar program tetap jalan di latar belakang
keyboard.wait()