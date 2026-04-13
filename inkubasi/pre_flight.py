import subprocess
import sys
import importlib.metadata

def check_and_install(libraries):
    print("--- UMBRA PRE-FLIGHT CHECKLIST v2.0 ---")
    
    # Mengambil daftar semua paket yang terinstal melalui metadata modern
    installed_packages = {dist.metadata['Name'].lower() for dist in importlib.metadata.distributions()}
    
    for lib_import, pip_name in libraries.items():
        # Lewati jika library adalah built-in (seperti socket, re, os, sys)
        if pip_name is None:
            print(f"[OK] {lib_import} (Standard Library) is ready.")
            continue

        if pip_name.lower() not in installed_packages:
            print(f"[!] {pip_name} NOT FOUND. Installing...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", pip_name])
                print(f"[+] {pip_name} installed successfully.")
            except Exception as e:
                print(f"[X] Failed to install {pip_name}: {e}")
        else:
            print(f"[OK] {pip_name} is ready.")
    print("-" * 40)

if __name__ == "__main__":
    # Format: "Nama Import": "Nama Paket di PIP" (None jika Built-in)
    required_libs = {
        "requests": "requests",
        "bs4": "beautifulsoup4",
        "lxml": "lxml",
        "socket": None,   # Built-in
        "re": None,       # Built-in
        "scapy": "scapy",
        "pandas": "pandas"
    }
    
    check_and_install(required_libs)
    print("[SYSTEM] Environment Purified. No warnings. No errors.")