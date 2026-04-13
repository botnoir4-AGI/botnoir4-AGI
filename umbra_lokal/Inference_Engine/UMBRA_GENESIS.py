import subprocess
import os
import sys
import shutil
from datetime import datetime
from duckduckgo_search import DDGS

# --- CONFIGURATION ---
MEMORY_FILE = "session_memory.txt"
BACKUP_FILE = "UMBRA_GENESIS.bak" # Cadangan nyawa kalau dia bunuh diri
VERSION = 2.1

def get_current_time_context():
    """Otomatis menyesuaikan waktu. Tidak peduli 2025 atau 2026."""
    return datetime.now().strftime("%A, %d %B %Y")

def search_internet(query):
    """Mata Internet Dinamis."""
    time_ctx = get_current_time_context()
    safe_query = f"{query} {time_ctx} latest info"
    print(f"\n--- 🔍 SEARCHING ({time_ctx}): {safe_query} ---")
    
    try:
        results = []
        with DDGS(timeout=25) as ddgs:
            for r in ddgs.text(safe_query, max_results=3):
                results.append(f"SOURCE: {r['title']}\nCONTENT: {r['body']}")
        return "\n---\n".join(results) if results else "NO_DATA_FOUND"
    except Exception as e: return f"ERR: {e}"

def self_evolution(instruction):
    """FITUR MATA DEWA: Skrip menulis ulang dirinya sendiri."""
    print("\n⚠️ WARNING: INITIATING SELF-EVOLUTION PROTOCOL...")
    print("Reading my own source code...")
    
    with open(__file__, "r", encoding="utf-8") as f:
        current_code = f.read()

    # Backup dulu sebelum operasi plastik
    shutil.copy(__file__, BACKUP_FILE)
    print(f"Backup created at {BACKUP_FILE}")

    prompt = (
        f"ROLE: Kamu adalah Python Coder Expert. Tugasmu adalah mengupdate source code Python di bawah ini.\n"
        f"CONTEXT: Skrip ini berjalan di NUC RAM 8GB. Code harus efisien.\n"
        f"REQUEST: User ingin mengubah logika skrip ini: '{instruction}'\n"
        f"CURRENT_CODE:\n