# C:\UMBRA_CORE\inkubasi\killswitch.py
import os
import signal
import subprocess

def emergency_stop():
    print("[!!!] EMERGENCY SHUTDOWN INITIATED [!!!]")
    # Mencari semua proses python yang menjalankan bridge_brain
    try:
        if os.name == 'nt': # Windows
            os.system("taskkill /F /IM python.exe /T")
        else:
            os.system("pkill -f python")
        print("[SUCCESS] Semua proses Umbra telah dihentikan.")
    except Exception as e:
        print(f"[FAILED] Gagal menghentikan sistem: {e}")

if __name__ == "__main__":
    emergency_stop()