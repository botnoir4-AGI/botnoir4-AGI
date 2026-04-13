import os
import sys
import re
import subprocess
import requests

# ==========================================
# KONFIGURASI GATEWAY
# ==========================================
GATEWAY_URL = "http://localhost:8001/v1/chat/completions"


def extract_code(content):
    """Coba beberapa pattern untuk ekstrak kode Python."""

    # Pattern 1: Blok markdown standar ```python ... ```
    pattern_md = r"```(?:python)?\s*(.*?)\s*```"
    match = re.search(pattern_md, content, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Pattern 2: Diawali kata "Python" lalu langsung kode
    pattern_raw = r"^\s*Python\s*\n(.*)"
    match = re.search(pattern_raw, content, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # Pattern 3: Deteksi kode Python langsung (import/def/class di awal)
    pattern_implicit = r"^((?:import |from |def |class |#).*)"
    match = re.search(pattern_implicit, content, re.DOTALL | re.MULTILINE)
    if match:
        return content.strip()

    return None


def execute_python_code(code):
    """Mengeksekusi kode secara lokal dengan filter konfirmasi."""
    tmp_file = r"C:\UMBRA_CORE\temp_task.py"

    print("\n" + "=" * 50)
    print("KODE YANG AKAN DIEKSEKUSI:")
    print("-" * 50)
    print(code)
    print("=" * 50)

    confirm = input("\n[?] IZINKAN EKSEKUSI KE SISTEM LOKAL? (Y/N): ").lower()
    if confirm != "y":
        print("[!] OPERASI DIBATALKAN.")
        return "USER_ABORTED"

    try:
        with open(tmp_file, "w", encoding="utf-8") as f:
            f.write(code)

        print("[*] MEMULAI EKSEKUSI...")
        result = subprocess.run(
            [sys.executable, tmp_file],
            capture_output=True,
            text=True,
            timeout=60,
        )

        output = result.stdout if result.stdout else result.stderr
        return output if output else "Sukses: Eksekusi selesai tanpa output."

    except Exception as e:
        return f"CRITICAL_ERROR: {str(e)}"

    finally:
        if os.path.exists(tmp_file):
            try:
                os.remove(tmp_file)
            except OSError:
                pass


def ask_gateway(task):
    """Komunikasi dengan Gateway dan ekstraksi kode."""
    payload = {
        "prompt": (
            "[SYSTEM: COMMANDER_MODE]\n"
            f"Tugas: {task}\n"
            "Instruksi: Jawab HANYA dengan kode Python. "
            "Wajib gunakan blok markdown: ```python ... ``` "
            "Jangan tambahkan teks penjelasan apapun di luar blok kode."
        ),
        "agent_name": "SYSTEM_COMMANDER",
        "reset_context": True,
    }

    try:
        response = requests.post(GATEWAY_URL, json=payload, timeout=300)
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]

        print(f"\n[DEBUG RAW]:\n{content}\n")  # Hapus baris ini kalau sudah stabil

        code_to_run = extract_code(content)

        if code_to_run:
            report = execute_python_code(code_to_run)
            print(f"\n[REPORT]:\n{report}")
        else:
            print("\n[!] Kode tidak terdeteksi. RAW RESPONSE:\n", content)

    except requests.RequestException as e:
        print(f"[!] CONNECTION_ERROR: {e}")
    except (KeyError, IndexError, ValueError) as e:
        print(f"[!] PARSE_ERROR: {e}")


if __name__ == "__main__":
    core_dir = r"C:\UMBRA_CORE"
    if not os.path.exists(core_dir):
        os.makedirs(core_dir)

    os.system("cls" if os.name == "nt" else "clear")
    print("=" * 60)
    print(" SYSTEM COMMANDER v1.1.2 - STABLE")
    print(" STATUS: Sinkronisasi Gateway Port 8001")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n[ARCHITECT]> ")
            if user_input.lower() in ["exit", "quit"]:
                break
            if not user_input.strip():
                continue
            ask_gateway(user_input)
        except KeyboardInterrupt:
            print("\n[!] Interrupted.")
            break
        except Exception as e:
            print(f"[!] ERROR: {e}")