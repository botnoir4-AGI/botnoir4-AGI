import zipfile
import os
import shutil
from datetime import datetime

SOURCE_DIR = r"C:\UMBRA_CORE\Docker"
ARCHIVE_NAME = f"C:\\UMBRA_CORE\\VAULT_LOOT_{datetime.now().strftime('%Y%m%d')}.zip"

def archive_loot():
    print(f"[*] Starting Archive Process for {SOURCE_DIR}...")
    try:
        with zipfile.ZipFile(ARCHIVE_NAME, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(SOURCE_DIR):
                for file in files:
                    file_path = os.path.join(root, file)
                    zipf.write(file_path, os.path.relpath(file_path, SOURCE_DIR))
                    print(f" [+] Archived: {file}")
        
        print(f"\n[!!!] SUCCESS: All loot moved to {ARCHIVE_NAME}")
        print("[*] Advice: Set a password to this ZIP and DELETE the original 'Docker' folder contents.")
    except Exception as e:
        print(f"[-] Error: {e}")

if __name__ == "__main__":
    archive_loot()