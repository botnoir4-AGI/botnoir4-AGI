"""
UMBRA COMMANDER v2.1
Mode Terminal Murni (Direct Execution)
"""

import os
import sys
import re
import subprocess
import requests

# ==========================================
# KONFIGURASI
# ==========================================
GATEWAY_URL = "http://localhost:8001/v1/chat/completions"
CORE_DIR    = r"C:\UMBRA_CORE"


def extract_code(content: str) -> str | None:
    """Ekstrak kode Python dari berbagai format response."""

    # Pattern 1: Blok markdown standar ```python ... ```
    match = re.search(r"```(?:python)?\s*(.*?)\s*```", content, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Pattern 2: Diawali kata "Python" lalu kode langsung
    match = re.search(r"^\s*Python\s*\n(.*)", content, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    return None


def execute_code(code: str) -> str:
    """Tampilkan kode, minta konfirmasi, lalu eksekusi."""
    tmp_file = os.path.join(CORE_DIR, "temp_task.py")

    print("\n" + "=" * 50)
    print("KODE YANG AKAN DIEKSEKUSI OLEH SISTEM:")
    print("-" * 50)
    print(code)
    print("=" * 50)

    confirm = input("\n[?] IZINKAN EKSEKUSI FISIK KE NUC? (Y/N): ").lower()
    if confirm != "y":
        return "OPERASI DIBATALKAN OLEH ARSITEK."

    try:
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.write(code)

        print("[*] MENGAKTIFKAN SUBPROCESS...")
        res = subprocess.run(
            [sys.executable, tmp_file],
            capture_output=True,
            text=True,
            timeout=120,
        )

        out = res.stdout if res.stdout else res.stderr
        return out if out else "Sukses: Kode tereksekusi tanpa output terminal."

    except subprocess.TimeoutExpired:
        return "TIMEOUT: Eksekusi melebihi 120 detik."
    except Exception as e:
        return f"CRITICAL_EXECUTION_ERROR: {str(e)}"

    finally:
        if os.path.exists(tmp_file):
            try:
                os.remove(tmp_file)
            except OSError:
                pass


def ask_umbra(task: str):
    """Kirim task ke gateway, ekstrak kode, eksekusi."""
    system_prompt = (
        f"[SYSTEM COMMANDER]\n"
        f"Tugas: {task}\n\n"
        "ATURAN MUTLAK:\n"
        "1. Jawab HANYA dengan kode Python dalam blok ```python ... ```.\n"
        "2. DILARANG memberikan teks penjelasan, salam, atau komentar di luar blok kode.\n"
        "3. Gunakan modul bawaan Python (os, sys, subprocess) jika memungkinkan."
    )

    payload = {
        "prompt": system_prompt,
        "agent_name": "Commander_CLI",
        "reset_context": True,
    }

    try:
        print(f"[*] Mengirim instruksi ke Gateway 8001...")
        res = requests.post(GATEWAY_URL, json=payload, timeout=300)

        if res.status_code != 200:
            print(f"[!] GATEWAY MENOLAK: HTTP {res.status_code}")
            return

        content = res.json()["choices"][0]["message"]["content"]
        code = extract_code(content)

        if code:
            report = execute_code(code)
            print(f"\n[HASIL OPERASI]:\n{report}")
        else:
            print(f"\n[!] GAGAL MENGEKSTRAK KODE. RAW OUTPUT:\n{content}")

    except requests.RequestException as e:
        print(f"[!] KESALAHAN KONEKSI/TIMEOUT: {e}")
        print("    Pastikan gateway di port 8001 sedang berjalan.")
    except (KeyError, IndexError, ValueError) as e:
        print(f"[!] PARSE ERROR: {e}")


if __name__ == "__main__":
    os.makedirs(CORE_DIR, exist_ok=True)
    os.system("cls" if os.name == "nt" else "clear")

    print("=" * 60)
    print(" UMBRA COMMANDER v2.1 - TERMINAL MODE PURE")
    print(f" Target Gateway : {GATEWAY_URL}")
    print("=" * 60)

    while True:
        try:
            cmd = input("\n[ARCHITECT]> ").strip()
            if not cmd:
                continue
            if cmd.lower() in ["exit", "quit"]:
                print("[*] Commander terminated.")
                break
            ask_umbra(cmd)
        except KeyboardInterrupt:
            print("\n[!] Interrupted.")
            break
        except Exception as e:
            print(f"[!] ERROR: {e}")