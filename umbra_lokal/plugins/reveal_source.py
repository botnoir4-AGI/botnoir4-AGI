import subprocess
import os

def run():
    # 1. Jalankan perintah 'dir /s /b deploy\bot_01\source' via subprocess
    dir_command = "dir /s /b deploy\\bot_01\\source"
    process = subprocess.Popen(dir_command, shell=True, stdout=subprocess.PIPE)
    files = [file.decode('utf-8').strip() for file in process.stdout.readlines()]

    # 2. Jika folder itu kosong, cari di mana folder 'source' sebenarnya berada
    if not files:
        source_folder = "C:\\UMBRA_CORE\\source"
        for root, dirs, _ in os.walk("C:\\UMBRA_CORE"):
            if "source" in dirs:
                print(f"Folder 'source' found at {root}")
                break

    # 3. Status: Absolute Reconnaissance
    print("Absolute Reconnaissance Complete")