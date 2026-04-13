# UMBRA SKILL: list semua file di C:\UMBRA_CORE
# Generated: 2026-04-02 21:15
# Intent: list semua file di C:\UMBRA_CORE

import os

def list_umbra_core_files(directory=r'C:\\UMBRA_CORE'):
    print(f"--- UMBRA DIRECTORY INSPECTION: {directory} ---")
    try:
        if not os.path.exists(directory):
            print(f"CRITICAL: Path {directory} not found. Access denied or missing mount.")
            return

        items = os.listdir(directory)
        print(f"Total items found: {len(items)}")
        print("-" * 40)
        
        for item in items:
            item_path = os.path.join(directory, item)
            size = os.path.getsize(item_path) if os.path.isfile(item_path) else 0
            type_tag = "[DIR] " if os.path.isdir(item_path) else "[FILE]"
            print(f"{type_tag} {item:<25} | {size} bytes")
            
    except Exception as e:
        print(f"ERROR: Failed to access directory. Logic: {str(e)}")

if __name__ == '__main__':
    list_umbra_core_files()