"""
UMBRA COMMANDER v3.3
RAG Memory + Brutal Parser + Syntax Validator + System Execution
"""

import os
import sys
import uuid
import asyncio
import re
import subprocess
import ast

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
# BRUTAL PARSER + SYNTAX VALIDATOR
# ==========================================

CODE_KEYWORDS = (
    "import ", "from ", "def ", "class ", "print(",
    "os.", "sys.", "subprocess", "open(", "socket.",
    "psutil.", "platform.", "for ", "if ", "while ",
)

def looks_like_code(text: str) -> bool:
    """Cek apakah teks mengandung struktur kode Python."""
    if not text or not text.strip():
        return False
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    if not lines:
        return False
    code_lines = sum(
        1 for l in lines
        if any(kw in l for kw in CODE_KEYWORDS) or l.startswith("#")
    )
    prose_lines = sum(
        1 for l in lines
        if l.endswith(".") and not l.startswith("#") and "(" not in l
    )
    return code_lines > 0 and prose_lines < len(lines) * 0.4


def auto_inject_call(code: str) -> str:
    """
    Jika kode mendefinisikan fungsi tapi tidak memanggilnya,
    auto-inject pemanggil di bagian bawah agar output muncul.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code  # Biarkan validate_syntax yang handle

    # Kumpulkan semua nama fungsi yang didefinisikan di top-level
    defined_funcs = [
        node.name for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and
        isinstance(node.col_offset, int) and node.col_offset == 0
    ]

    if not defined_funcs:
        return code  # Tidak ada fungsi, tidak perlu inject

    # Cek apakah sudah ada if __name__ == "__main__" atau pemanggilan fungsi
    has_main_block = 'if __name__' in code
    has_call = any(f"{fn}(" in code.split("def " + fn)[1]
                   if f"def {fn}" in code else False
                   for fn in defined_funcs)

    if has_main_block or has_call:
        return code  # Sudah ada pemanggil

    # Inject pemanggilan fungsi pertama yang ditemukan
    main_func = defined_funcs[0]
    injected = code.rstrip() + (
        f"\n\nif __name__ == '__main__':\n"
        f"    _r = {main_func}()\n"
        f"    if _r is not None:\n"
        f"        print(_r)\n"
    )
    return injected


def validate_syntax(code: str) -> tuple[bool, str]:
    """
    Validasi syntax Python sebelum eksekusi menggunakan ast.parse.
    Return (valid: bool, error_message: str)
    """
    try:
        ast.parse(code)
        return True, ""
    except SyntaxError as e:
        return False, f"SyntaxError baris {e.lineno}: {e.msg}"
    except Exception as e:
        return False, str(e)


def extract_code(content: str) -> str | None:
    """
    Brutal parser — tangani semua format response LLM.
    Setiap kandidat divalidasi looks_like_code sebelum dikembalikan.
    """

    # Pattern 1: ```python\\n...\\n``` (dengan newline eksplisit)
    match = re.search(
        r"```(?:python)?\s*\n(.*?)\n\s*```",
        content,
        re.DOTALL | re.IGNORECASE
    )
    if match:
        candidate = match.group(1).strip()
        if looks_like_code(candidate):
            return candidate

    # Pattern 1b: Fallback tanpa newline setelah backtick
    match = re.search(
        r"```(?:python)?\s*(.*?)\s*```",
        content,
        re.DOTALL | re.IGNORECASE
    )
    if match:
        candidate = match.group(1).strip()
        if looks_like_code(candidate):
            return candidate

    # Pattern 2: Format Gemini UI — "Python\n" atau "python\n" diikuti kode
    for marker in ("Python\n", "python\n"):
        if marker in content:
            code_part = content.split(marker)[-1].strip()
            # Potong di paragraf pertama yang bukan kode
            code_part = re.split(
                r"\n\n(?!\s*(import|from|def|class|print|os\.|sys\.|#|\s))",
                code_part
            )[0]
            if looks_like_code(code_part):
                return code_part.strip()

    # Pattern 3: Kode murni tanpa wrapper apapun
    stripped = content.strip()
    if stripped.startswith((
        "import ", "from ", "def ", "class ",
        "print(", "os.", "sys.", "subprocess.", "socket."
    )):
        if looks_like_code(stripped):
            return stripped

    return None


# ==========================================
# EKSEKUTOR
# ==========================================

async def execute_system(code: str) -> str:
    """Tulis ke file sementara, eksekusi, return output."""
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
    """RAG recall → prompt → gateway → validasi → eksekusi atau chat."""

    # 1. RAG RECALL — query ganda: input asli + keyword identitas
    context = ""
    try:
        total = memory_col.count()
        if total > 0:
            # Query dengan dua teks sekaligus untuk recall lebih luas
            expanded_queries = [user_input, "nama NUC identitas operator sistem"]
            results = memory_col.query(
                query_texts=expanded_queries,
                n_results=min(5, total),
            )
            # Gabungkan hasil dari kedua query, deduplikasi by content
            seen = set()
            docs = []
            for doc_list in results["documents"]:
                for doc in doc_list:
                    if doc not in seen:
                        seen.add(doc)
                        docs.append(doc)
            if docs:
                context = "\n".join([f"- {doc}" for doc in docs])
    except Exception:
        pass

    # 2. SYSTEM PROMPT — context diframing sebagai FAKTA WAJIB DIGUNAKAN
    context_block = (
        f"=== FAKTA DARI MEMORI (WAJIB DIGUNAKAN, BUKAN DIABAIKAN) ===\n"
        f"{context}\n"
        f"=== END MEMORI ===\n"
        if context else
        "(belum ada memori tersimpan)\n"
    )

    prompt = (
        "Kamu adalah UMBRA, agen diagnostik teknis yang berjalan di NUC lokal.\n"
        "Fakta dan konteks dari sesi sebelumnya yang WAJIB kamu ingat dan gunakan:\n"
        f"{context_block}\n"
        "ATURAN KETAT:\n"
        "1. Jika user minta aksi sistem, jawab HANYA dengan blok ```python\\n...\\n```.\n"
        "2. WAJIB tutup semua string — terutama f-string triple-quote — dengan benar.\n"
        "3. WAJIB panggil semua fungsi di bagian bawah dengan:\n"
        "   if __name__ == '__main__':\\n       nama_fungsi()\n"
        "4. Tanpa pemanggilan fungsi, kode tidak akan menghasilkan output apapun.\n"
        "5. DILARANG teks pengantar atau penutup di luar blok kode.\n"
        "6. Jika hanya ngobrol, jawab ringkas dan gunakan fakta memori di atas.\n"
        "7. Jika diminta output JSON, return JSON saja.\n\n"
        f"USER: {user_input}"
    )

    print("[*] Mengirim ke Gateway...")

    # 3. REQUEST KE GATEWAY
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

    except requests.Timeout:
        print("[!] TIMEOUT: Gateway tidak merespons dalam 300 detik.")
        return
    except requests.RequestException as e:
        print(f"[!] KONEKSI GAGAL: {e}")
        return
    except (KeyError, IndexError, ValueError) as e:
        print(f"[!] PARSE ERROR response gateway: {e}")
        return

    # 4. EXTRACT KODE
    code = extract_code(ans)
    is_code = code and any(kw in code for kw in CODE_KEYWORDS)

    if is_code:
        # 5. AUTO-INJECT PEMANGGIL FUNGSI JIKA TIDAK ADA
        code = auto_inject_call(code)

        # 6. VALIDASI SYNTAX SEBELUM TANYA USER
        valid, err_msg = validate_syntax(code)

        if not valid:
            print(f"\n[!] KODE DITOLAK — SYNTAX ERROR TERDETEKSI:")
            print(f"    {err_msg}")
            print(f"\n[RAW CODE DARI LLM]:\n{code}")
            print("\n[!] Kode tidak dieksekusi. Coba ulangi perintah.")
            # Simpan ke memory agar LLM tau ada error
            memory_col.add(
                documents=[f"Task: {user_input} | ERROR: Syntax invalid — {err_msg}"],
                ids=[f"err_{uuid.uuid4().hex[:8]}"],
            )
            return

        print(f"\n[UMBRA PROPOSES CODE]:\n{'='*40}\n{code}\n{'='*40}")
        confirm = input("\n[?] EKSEKUSI KE SISTEM LOKAL? (Y/N): ").lower()

        if confirm == "y":
            print("[*] Mengeksekusi...")
            result = await execute_system(code)
            print(f"\n[OUTPUT]:\n{result}")
            memory_col.add(
                documents=[f"Task: {user_input} | Result: {result[:500]}"],
                ids=[f"ex_{uuid.uuid4().hex[:8]}"],
            )
        else:
            print("[!] Dibatalkan.")

    else:
        print(f"\n[UMBRA]:\n{ans}")
        memory_col.add(
            documents=[f"Talk: {user_input} | Umbra: {ans[:500]}"],
            ids=[f"ch_{uuid.uuid4().hex[:8]}"],
        )


# ==========================================
# ENTRY POINT
# ==========================================

async def main():
    os.system("cls" if os.name == "nt" else "clear")
    print("=" * 60)
    print(" UMBRA v3.5 — RAG FIXED | ONLINE")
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
