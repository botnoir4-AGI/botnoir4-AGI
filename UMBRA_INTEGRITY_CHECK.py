import os

# Daftar folder yang ingin kamu pantau
WATCH_PATHS = ["C:\\UMBRA_CORE", "C:\\Users\\user\\Downloads"]
# File yang tidak boleh sembarangan ada
DANGER_EXT = [".env", ".sql", ".db", ".bak", ".config"]

def scan_vulnerabilities():
    print("[*] UMBRA INTEGRITY CHECK: Scanning for exposed assets...")
    found = False
    for path in WATCH_PATHS:
        for root, dirs, files in os.walk(path):
            for file in files:
                if any(file.endswith(ext) for ext in DANGER_EXT):
                    print(f"[!] WARNING: Sensitive file found in public path: {os.path.join(root, file)}")
                    found = True
    if not found:
        print("[+] System Integrity: SECURE.")

if __name__ == "__main__":
    scan_vulnerabilities()