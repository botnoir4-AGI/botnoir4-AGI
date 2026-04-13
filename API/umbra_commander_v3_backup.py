"""
UMBRA COMMANDER v3.1 — THE SINGULARITY (REINFORCED)
RAG Memory + System Execution + Brutal Parser
"""

import os
import sys
import uuid
import asyncio
import re
import subprocess

import requests
import chromadb

# ==========================================
# KONFIGURASI
# ==========================================
GATEWAY_URL = "http://localhost:8001/v1/chat/completions"
CHROMA_PATH = r"C:\UMBRA_CORE\chroma_db"
CORE_DIR    = r"C:\UMBRA_CORE"

os.makedirs(CORE_DIR, exist_ok=True)

chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
memory_col = chroma_client.get_or_create_collection(
    name="umbra_memory",
    metadata={"hnsw:space": "cosine"}
)


# ==========================================
# PARSER
# ==========================================

def extract_code(content: str) -> str | None:
    """Parser brutal untuk menangani berbagai format response."""

    # 1. Standar markdown ```python ... ```
    match = re.search(r"```(?:python)?\s*(.*?)\s*```", content, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()

    # 2. Format UI Gemini: "Python\n" diikuti langsung kode
    if "Python\n" in content:
        code_part = content.split("Python\n")[-1].strip()
        code_part = re.split(r"\n\n\[?UMBRA\]?|\n\nPing-nya", code_part)[0]
        return code_part.strip()

    # 3. Fallback: kode murni tanpa header apapun
    if content.strip().startswith(("import ", "def ", "print(")):
        return content.strip()

    return None


# ==========================================
# EKSEKUTOR
# ==========================================

async def execute_system(code: str) -> str:
    """Tulis ke file sementara lalu eksekusi."""
    tmp = os.path.join(CORE_DIR, "exec.py")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(code)

        res = subprocess.run(
            [sys.executable, tmp],
            capture_output=True,
            text=True,
            timeout=60,
        )
        out = res.stdout if res.stdout else res.stderr
        return out if out else "Sukses tanpa output."

    except subprocess.TimeoutExpired:
        return "TIMEOUT: Eksekusi melebihi 60 detik."
    except Exception as e:
        return f"CRITICAL_ERROR: {str(e)}"
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


# ==========================================
# PIPELINE UTAMA
# ==========================================

async def ask_umbra(user_input: str):
    """RAG recall → kirim ke gateway → route ke eksekusi atau chat."""

    # 1. RAG RECALL
    context = ""
    try:
        total = memory_col.count()
        if total > 0:
            results = memory_col.query(
                query_texts=[user_input],
                n_results=min(3, total)
            )
            if results and results["documents"] and results["documents"][0]:
                context = "\n".join([f"- {doc}" for doc in results["documents"][0]])
    except Exception:
        pass

    # 2. BANGUN PROMPT
    prompt = (
        "[SISTEM MUTLAK]\n"
        "Lu adalah UMBRA, agen AI berdaulat yang berjalan secara lokal.\n"
        f"Data Memori:\n{context}\n\n"
        "ATURAN EKSEKUSI:\n"
        "1. JIKA user menyuruh aksi sistem (cek ping, hapus file, cek IP, dsb), "
        "WAJIB jawab HANYA dengan blok kode Python. DILARANG KERAS pakai teks pengantar/penutup!\n"
        "2. JIKA user hanya bertanya/ngobrol biasa, jawab santai tanpa kode.\n\n"
        f"USER: {user_input}"
    )

    print("[*] Sinkronisasi ke Core...")

    # 3. KIRIM KE GATEWAY
    try:
        response = await asyncio.to_thread(
            requests.post,
            GATEWAY_URL,
            json={"prompt": prompt, "reset_context": True},
            timeout=300,
        )
        if response.status_code != 200:
            print(f"[!] GATEWAY ERROR: HTTP {response.status_code}")
            return
        ans = response.json()["choices"][0]["message"]["content"]

    except requests.RequestException as e:
        print(f"[!] KONEKSI GAGAL: {e}")
        return
    except (KeyError, IndexError, ValueError) as e:
        print(f"[!] PARSE ERROR: {e}")
        return

    # 4. ROUTING: KODE ATAU CHAT?
    code = extract_code(ans)

    if code and any(kw in code for kw in ("import ", "def ", "print(")):
        print(f"\n[UMBRA MENGUSULKAN KODE]:\n{'='*40}\n{code}\n{'='*40}")
        confirm = input("\n[?] IZINKAN EKSEKUSI KE NUC? (Y/N): ").lower()
        if confirm == "y":
            print("[*] Mengeksekusi...")
            result = await execute_system(code)
            print(f"\n[HASIL_EKSEKUSI]:\n{result}")
            memory_col.add(
                documents=[f"User: {user_input} | Hasil: {result[:500]}"],
                ids=[f"exec_{uuid.uuid4().hex[:8]}"]
            )
        else:
            print("[!] Eksekusi dibatalkan.")
    else:
        print(f"\n[UMBRA]:\n{ans}")
        memory_col.add(
            documents=[f"User: {user_input} | Umbra: {ans[:500]}"],
            ids=[f"chat_{uuid.uuid4().hex[:8]}"]
        )


# ==========================================
# ENTRY POINT
# ==========================================

async def main():
    os.system("cls" if os.name == "nt" else "clear")
    print("=" * 60)
    print(" UMBRA v3.1 — SINGULARITY ONLINE (FIXED PARSER)")
    print(f" Gateway : {GATEWAY_URL}")
    print(f" Memory  : {CHROMA_PATH}")
    print("=" * 60)

    while True:
        try:
            cmd = input("\n[ARCHITECT]> ").strip()
            if not cmd:
                continue
            if cmd.lower() in ["exit", "quit"]:
                print("[*] UMBRA terminated.")
                break
            await ask_umbra(cmd)
        except KeyboardInterrupt:
            print("\n[!] Interrupted.")
            break
        except Exception as e:
            print(f"[!] ERROR: {e}")


if __name__ == "__main__":
    asyncio.run(main())