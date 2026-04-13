"""
UMBRA LUCIDFORGE v1.0 — Self-Repair & Self-Strengthen Module
Fungsi: UMBRA bisa memperbaiki dan memperkuat kode-nya sendiri tanpa campur tangan Arsitek.
Dipanggil oleh Brain secara proaktif atau via perintah manual.
"""
import os, ast, json, shutil, time, requests, hashlib
from datetime import datetime

# ==========================================
# KONFIGURASI
# ==========================================
CORE_DIR     = r"C:\UMBRA_CORE"
BACKUP_DIR   = os.path.join(CORE_DIR, "LUCIDFORGE_BACKUP")
GATEWAY_URL  = "http://localhost:8001/v1/chat/completions"
FORGE_LOG    = os.path.join(CORE_DIR, "lucidforge.log")

# File-file UMBRA yang boleh disentuh LucidForge
UMBRA_FILES = [
    r"C:\UMBRA_CORE\umbra_pulse.py",
    r"C:\UMBRA_CORE\umbra_brain.py",
    r"C:\UMBRA_CORE\umbra_lucidforge.py",
]

os.makedirs(BACKUP_DIR, exist_ok=True)

# ==========================================
# LOGGER
# ==========================================
def forge_log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    try:
        with open(FORGE_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except: pass

# ==========================================
# BACKUP
# ==========================================
def backup_file(filepath):
    if not os.path.exists(filepath):
        return None
    fname = os.path.basename(filepath)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join(BACKUP_DIR, f"{fname}.{ts}.bak")
    shutil.copy2(filepath, dst)
    forge_log(f"[BACKUP] {fname} → {dst}")
    return dst

# ==========================================
# SYNTAX CHECKER
# ==========================================
def check_syntax(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            source = f.read()
        ast.parse(source)
        return True, source, ""
    except SyntaxError as e:
        return False, "", f"SyntaxError baris {e.lineno}: {e.msg}"
    except Exception as e:
        return False, "", str(e)

# ==========================================
# HASH
# ==========================================
def file_hash(filepath):
    try:
        with open(filepath, "rb") as f:
            return hashlib.md5(f.read()).hexdigest()
    except:
        return ""

# ==========================================
# GATEWAY CALL — FIX: Timeout 600 detik
# ==========================================
def call_gateway(prompt):
    try:
        res = requests.post(
            GATEWAY_URL,
            json={"prompt": prompt, "reset_context": False},
            timeout=600,  # FIX: 120 → 600
        )
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        forge_log(f"[GATEWAY_ERR] {e}")
        return ""

# ==========================================
# EXTRACTOR — FIX: Regex 3 backtick + fallback agresif
# ==========================================
def extract_code(text):
    import re
    
    # Pattern 1: ```python ... ``` (3 backticks)
    match = re.search(r"```(?:python)?\s*\n(.*?)\n?\s*```", text, re.DOTALL | re.IGNORECASE)
    if match:
        candidate = match.group(1).strip()
        if candidate.startswith(("import ", "from ", "def ", "class ", "\"\"\"")):
            return candidate
    
    # Pattern 2: "Python" marker tanpa backtick
    match = re.search(r"[Pp]ython\s*\n(.*?)(?:\n\n[A-Z]|\Z)", text, re.DOTALL)
    if match:
        candidate = match.group(1).strip()
        if candidate.startswith(("import ", "from ", "def ", "class ", "\"\"\"")):
            return candidate
    
    # Pattern 3: Cari langsung kode Python (fallback agresif)
    lines = text.strip().split("\n")
    code_lines = []
    in_code = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(("import ", "from ", "def ", "class ", "\"\"\"", "'''")):
            in_code = True
        if in_code:
            code_lines.append(line)
    
    if code_lines:
        candidate = "\n".join(code_lines).strip()
        if candidate.startswith(("import ", "from ", "def ", "class ")):
            return candidate
    
    # Pattern 4: Seluruh text adalah kode
    stripped = text.strip()
    if stripped.startswith(("import ", "from ", "def ", "class ")):
        return stripped
    
    return ""

# ==========================================
# REPAIR
# ==========================================
def repair_file(filepath):
    valid, source, error = check_syntax(filepath)
    if valid:
        forge_log(f"[OK] {os.path.basename(filepath)} — syntax bersih, tidak perlu repair.")
        return True
    
    forge_log(f"[BROKEN] {os.path.basename(filepath)} — {error}")
    forge_log(f"[REPAIR] Meminta gateway memperbaiki...")

    with open(filepath, "r", encoding="utf-8") as f:
        broken_source = f.read()

    prompt = (
        f"File Python berikut memiliki error:\n\n```python\n{broken_source}\n```\n\n"
        f"ERROR: {error}\n\n"
        "TUGAS: Perbaiki kode tersebut. Pertahankan semua logika asli.\n"
        "JAWAB HANYA DENGAN BLOK KODE. JANGAN ADA TEKS PENJELASAN.\n"
        "Format: ```python\n...kode...\n```"
    )

    response = call_gateway(prompt)
    fixed = extract_code(response)

    if not fixed:
        forge_log(f"[REPAIR_FAIL] Gateway tidak menghasilkan kode valid.")
        forge_log(f"[DEBUG] Raw response: {response[:500]}...")
        return False

    try:
        ast.parse(fixed)
    except SyntaxError as e:
        forge_log(f"[REPAIR_FAIL] Hasil gateway masih error: {e}")
        return False

    backup_file(filepath)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(fixed)

    forge_log(f"[REPAIRED] {os.path.basename(filepath)} berhasil diperbaiki.")
    return True

# ==========================================
# STRENGTHEN — FIX: Prompt lebih agresif
# ==========================================
def strengthen_file(filepath, goal="Perkuat logika, tambah error handling, optimalkan performa."):
    valid, source, error = check_syntax(filepath)
    if not valid:
        forge_log(f"[SKIP_STRENGTHEN] {os.path.basename(filepath)} masih broken, repair dulu.")
        return False
    
    forge_log(f"[STRENGTHEN] Memproses {os.path.basename(filepath)}...")

    prompt = (
        f"Ini adalah file Python sistem UMBRA:\n\n```python\n{source}\n```\n\n"
        f"TUGAS: {goal}\n\n"
        "ATURAN KERAS:\n"
        "1. JAWAB HANYA DENGAN BLOK KODE PYTHON.\n"
        "2. JANGAN ADA TEKS PENJELASAN SAMA SEKALI.\n"
        "3. JANGAN ADA 'Saya akan...', 'Berikut...', dll.\n"
        "4. Langsung mulai dengan ```python\n"
        "5. Jika tidak ada perubahan, return kode asli.\n"
        "6. Format output: ```python\n...kode lengkap...\n```"
    )

    response = call_gateway(prompt)
    strengthened = extract_code(response)

    if not strengthened:
        forge_log(f"[STRENGTHEN_FAIL] Tidak ada output valid dari gateway.")
        forge_log(f"[DEBUG] Raw response: {response[:500]}...")
        return False

    try:
        ast.parse(strengthened)
    except SyntaxError as e:
        forge_log(f"[STRENGTHEN_FAIL] Hasil masih punya syntax error: {e}")
        return False

    old_hash = file_hash(filepath)
    tmp_path = filepath + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(strengthened)
    new_hash = file_hash(tmp_path)
    os.remove(tmp_path)

    if old_hash == new_hash:
        forge_log(f"[STRENGTHEN] Tidak ada perubahan signifikan.")
        return True

    backup_file(filepath)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(strengthened)

    forge_log(f"[STRENGTHENED] {os.path.basename(filepath)} berhasil diperkuat.")
    return True

# ==========================================
# FULL CYCLE
# ==========================================
def run_full_forge_cycle(strengthen=True):
    forge_log("=" * 50)
    forge_log("LUCIDFORGE CYCLE DIMULAI")
    forge_log("=" * 50)
    results = {}

    for filepath in UMBRA_FILES:
        if not os.path.exists(filepath):
            forge_log(f"[SKIP] File tidak ditemukan: {filepath}")
            results[filepath] = "NOT_FOUND"
            continue

        fname = os.path.basename(filepath)
        repaired = repair_file(filepath)
        if not repaired:
            results[filepath] = "REPAIR_FAILED"
            continue

        if strengthen:
            time.sleep(2)
            strengthen_file(filepath)

        results[filepath] = "OK"

    forge_log("=" * 50)
    forge_log("LUCIDFORGE CYCLE SELESAI")
    for path, status in results.items():
        forge_log(f"  {os.path.basename(path)}: {status}")
    forge_log("=" * 50)

    return results

# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    if mode == "repair_only":
        forge_log("Mode: REPAIR ONLY")
        for f in UMBRA_FILES:
            repair_file(f)
    elif mode == "strengthen_only":
        forge_log("Mode: STRENGTHEN ONLY")
        for f in UMBRA_FILES:
            strengthen_file(f)
    else:
        run_full_forge_cycle(strengthen=True)