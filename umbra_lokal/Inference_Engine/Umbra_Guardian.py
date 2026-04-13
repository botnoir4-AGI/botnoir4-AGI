import os
import time
import subprocess
import psutil

# --- CONFIGURATION ---
# Sesuaikan path ini dengan lokasi Chrome Anda
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
# URL Dashboard Mining Anda (Grass/DAWN)
MINING_URL = "https://app.getgrass.io/dashboard" 

def is_chrome_running():
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] == "chrome.exe":
            return True
    return False

def emergency_cleanup():
    print("!!! CRITICAL RAM DETECTED - Cleaning Standby Memory...")
    # Membersihkan proses chrome yang 'hang' atau sisa-sisa lama
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] in ["chrome.exe", "msedge.exe"]:
            try:
                proc.terminate()
            except: pass
    time.sleep(2)

print("--- UMBRA GUARDIAN ACTIVE ---")
print(f"Monitoring Resource for 8GB RAM Hardware...")

while True:
    try:
        mem = psutil.virtual_memory().percent
        
        # 1. Jika RAM di atas 97%, bersihkan paksa sebelum sistem freeze
        if mem > 97:
            emergency_cleanup()
            
        # 2. Cek apakah Browser Mining masih hidup
        if not is_chrome_running():
            print(f"[{time.strftime('%H:%M:%S')}] Mining Browser not detected. Restarting...")
            # Menjalankan Chrome kembali ke URL Mining
            subprocess.Popen([CHROME_PATH, MINING_URL])
        
        # 3. Heartbeat monitor
        if mem > 90:
            print(f"[{time.strftime('%H:%M:%S')}] System Strain: {mem}% RAM used.")
            
    except Exception as e:
        print(f"Guardian Error: {e}")
    
    time.sleep(30) # Cek setiap 30 detik