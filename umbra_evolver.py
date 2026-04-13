"""
UMBRA EVOLVER v1.0 — Autonomous Function Injector
Fungsi: Tambah fungsi baru ke server tanpa merombak yang sudah ada.
Dipanggil oleh Brain saat deteksi kebutuhan kapabilitas baru.
"""
import os, sys, ast, re, uuid, subprocess, requests
from datetime import datetime

CORE_DIR    = r"C:\UMBRA_CORE"
SERVER_FILE = os.path.join(CORE_DIR, "umbra_server.py")
BACKUP_DIR  = os.path.join(CORE_DIR, "EVOLVER_BACKUP")
GATEWAY_URL = "http://localhost:8001/v1/chat/completions"
SERVER_URL  = "http://localhost:8000"

os.makedirs(BACKUP_DIR, exist_ok=True)

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] EVOLVER: {msg}")

def backup(filepath):
    ts  = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join(BACKUP_DIR, f"{os.path.basename(filepath)}.{ts}.bak")
    with open(filepath, "r", encoding="utf-8") as f: content = f.read()
    with open(dst, "w", encoding="utf-8") as f: f.write(content)
    log(f"Backup: {dst}")
    return content

def verify_syntax(code):
    try:
        ast.parse(code)
        return True, ""
    except SyntaxError as e:
        return False, f"baris {e.lineno}: {e.msg}"

def function_exists(source, func_name):
    """Cek apakah fungsi sudah ada di file."""
    return bool(re.search(rf"^def {func_name}\(|^async def {func_name}\(", 
                          source, re.MULTILINE))

def inject_function(func_name, new_func_code):
    """
    Tambah fungsi baru ke server file.
    TIDAK mengganti fungsi yang sudah ada — hanya append.
    """
    ok, err = verify_syntax(new_func_code)
    if not ok:
        log(f"Syntax error pada fungsi baru: {err}")
        return False, err

    source = backup(SERVER_FILE)

    if function_exists(source, func_name):
        log(f"Fungsi {func_name} sudah ada — skip inject.")
        return True, "already_exists"

    # Sisipkan sebelum baris 'if __name__'
    insert_marker = "\nif __name__ == \"__main__\":"
    if insert_marker in source:
        new_source = source.replace(
            insert_marker,
            f"\n\n# === INJECTED BY EVOLVER {datetime.now().strftime('%Y-%m-%d')} ===\n"
            f"{new_func_code}\n"
            f"{insert_marker}"
        )
    else:
        new_source = source + f"\n\n{new_func_code}\n"

    ok2, err2 = verify_syntax(new_source)
    if not ok2:
        log(f"File hasil inject tidak valid: {err2} — rollback")
        return False, err2

    with open(SERVER_FILE, "w", encoding="utf-8") as f:
        f.write(new_source)

    log(f"Fungsi {func_name} berhasil diinjeksi.")
    return True, "injected"

def ask_gateway_for_function(capability_description):
    """Minta gateway generate fungsi Python baru berdasarkan kebutuhan."""
    prompt = (
        f"Generate satu fungsi Python untuk sistem UMBRA Server (FastAPI).\n\n"
        f"KEBUTUHAN: {capability_description}\n\n"
        "ATURAN:\n"
        "1. Hanya satu fungsi, lengkap dan bisa langsung dipakai.\n"
        "2. Tambahkan docstring singkat.\n"
        "3. Error handling yang proper.\n"
        "4. Jawab HANYA dengan blok ```python\\n...\\n```."
    )
    try:
        res = requests.post(GATEWAY_URL,
            json={"prompt": prompt, "reset_context": True}, timeout=60)
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        log(f"Gateway error: {e}")
        return ""

def extract_code(text):
    import re
    m = re.search(r"```(?:python)?\s*\n(.*?)\n?\s*```", text, re.DOTALL | re.IGNORECASE)
    return m.group(1).strip() if m else ""

def notify_server(func_name, status):
    """Beritahu Server bahwa ada fungsi baru."""
    try:
        requests.post(f"{SERVER_URL}/brain/event", json={
            "event_type": "EVOLUTION",
            "data":       f"Fungsi baru: {func_name} | Status: {status}",
            "decision":   status,
        }, timeout=3)
    except: pass

def run_evolution(capability_description, func_name=None):
    """
    Flow lengkap:
    1. Minta gateway generate fungsi
    2. Verifikasi syntax
    3. Inject ke server (tanpa rombak yang ada)
    4. Notify server
    """
    log(f"Evolution dimulai: {capability_description[:60]}")

    raw  = ask_gateway_for_function(capability_description)
    code = extract_code(raw)

    if not code:
        log("Gateway tidak menghasilkan kode valid.")
        return False

    # Ekstrak nama fungsi dari kode
    m = re.search(r"^(?:async )?def (\w+)\(", code, re.MULTILINE)
    if not m:
        log("Tidak bisa ekstrak nama fungsi.")
        return False

    detected_name = func_name or m.group(1)
    ok, status    = inject_function(detected_name, code)

    notify_server(detected_name, status)
    log(f"Selesai: {detected_name} — {status}")
    return ok

if __name__ == "__main__":
    # Contoh: Brain panggil evolver untuk tambah kapabilitas baru
    import sys
    desc = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else ""
    if desc:
        run_evolution(desc)
    else:
        print("Usage: python umbra_evolver.py 'deskripsi fungsi yang dibutuhkan'")
        print("Contoh: python umbra_evolver.py 'fungsi untuk monitor suhu CPU'")
