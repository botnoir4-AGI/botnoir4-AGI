import os
import time
import subprocess

PATH_TO_WATCH = "C:/UMBRA_CORE"

def auto_analyze(filename):
    # Memicu analyzer.py secara otomatis menggunakan subprocess
    if filename.endswith(".txt") or filename.endswith(".py"):
        print(f"[*] POC Triggered: Automatically analyzing {filename}...")
        subprocess.run(["python", "C:/UMBRA_CORE/analyzer.py"], input=filename, text=True)

def watch_folder():
    print(f"UMBRA POC: Monitoring & Auto-Analysis active on {PATH_TO_WATCH}...")
    before = dict([(f, None) for f in os.listdir(PATH_TO_WATCH)])
    while True:
        time.sleep(2)
        after = dict([(f, None) for f in os.listdir(PATH_TO_WATCH)])
        added = [f for f in after if not f in before]
        for f in added:
            print(f"\n[!] ALERT: New file detected: {f}")
            auto_analyze(f) # <-- Bagian ini yang buat dia otomatis manggil otak
        before = after

if __name__ == "__main__":
    if not os.path.exists(PATH_TO_WATCH):
        os.makedirs(PATH_TO_WATCH)
    watch_folder()