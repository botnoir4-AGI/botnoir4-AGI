"""
UMBRA COMMANDER v3.6 — SELF-HEAL + DUAL-MODE BRIDGE
Terminal manual + WA Bridge + Self-Healing Executor
"""

import os, sys, json, asyncio, re, subprocess, uuid, ast
import requests
import chromadb

# ==========================================
# KONFIGURASI
# ==========================================
BRIDGE_CMD     = r"C:\UMBRA_CORE\bridge_cmd.tmp"
BRIDGE_REPLY   = r"C:\UMBRA_CORE\bridge_reply.tmp"
BRIDGE_CONFIRM = r"C:\UMBRA_CORE\bridge_confirm.tmp"
CORE_DIR       = r"C:\UMBRA_CORE"
GATEWAY_URL    = "http://localhost:8001/v1/chat/completions"
MAX_RETRIES    = 5

os.makedirs(CORE_DIR, exist_ok=True)

chroma_client = chromadb.PersistentClient(path=os.path.join(CORE_DIR, "chroma_db"))
memory_col    = chroma_client.get_or_create_collection(
    name="umbra_memory",
    metadata={"hnsw:space": "cosine"}
)
srac_memory   = chroma_client.get_or_create_collection(name="umbra_srac_core")

CODE_KEYWORDS = (
    "import ", "from ", "def ", "class ", "print(",
    "os.", "sys.", "subprocess", "open(", "socket.",
    "psutil.", "platform.", "for ", "if ", "while ",
)

# ==========================================
# BRUTAL PARSER
# ==========================================
def looks_like_code(text):
    if not text or not text.strip():
        return False
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    if not lines:
        return False
    code_lines  = sum(1 for l in lines if any(kw in l for kw in CODE_KEYWORDS) or l.startswith("#"))
    prose_lines = sum(1 for l in lines if l.endswith(".") and not l.startswith("#") and "(" not in l)
    return code_lines > 0 and prose_lines < len(lines) * 0.4


def extract_code(content):
    if not content:
        return None

    match = re.search(r"```(?:python)?\s*\n(.*?)\n\s*```", content, re.DOTALL | re.IGNORECASE)
    if match:
        candidate = match.group(1).strip()
        if looks_like_code(candidate):
            return candidate

    match = re.search(r"```(?:python)?\s*(.*?)\s*```", content, re.DOTALL | re.IGNORECASE)
    if match:
        candidate = match.group(1).strip()
        if looks_like_code(candidate):
            return candidate

    for marker in ("Python\n", "python\n"):
        if marker in content:
            code_part = content.split(marker)[-1].strip()
            code_part = re.split(r"\n\n(?!\s*(import|from|def|class|print|os\.|sys\.|#|\s))", code_part)[0]
            if looks_like_code(code_part):
                return code_part.strip()

    stripped = content.strip()
    if stripped.startswith(("import ", "from ", "def ", "class ", "print(", "os.", "sys.")):
        if looks_like_code(stripped):
            return stripped

    return None


def sanitize_code(code):
    # Fix 1: tutup triple-quote terpotong
    lines, in_triple, triple_ch = code.splitlines(), False, None
    for line in lines:
        for q in ('"""', "'''"):
            idx = 0
            while True:
                pos = line.find(q, idx)
                if pos == -1:
                    break
                if not in_triple:
                    in_triple, triple_ch = True, q
                elif triple_ch == q:
                    in_triple, triple_ch = False, None
                idx = pos + 3
    if in_triple and triple_ch:
        code = code.rstrip() + "\n" + triple_ch + "\n"

    # Fix 2: escape backslash Windows path
    code = re.sub(r'(?<!\\)\\([UuNx])', r'\\\\\1', code)

    # Fix 3: auto-correct hallucination
    code = code.replace("_name_", "__name__").replace("_main_", "__main__")

    return code


def auto_inject_call(code):
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code

    defined_funcs = [
        node.name for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.col_offset == 0
    ]
    if not defined_funcs:
        return code

    has_main = "if __name__" in code
    has_call = any(
        f"{fn}(" in code.split(f"def {fn}")[1]
        if f"def {fn}" in code else False
        for fn in defined_funcs
    )
    if has_main or has_call:
        return code

    fn = defined_funcs[0]
    return code.rstrip() + (
        f"\n\nif __name__ == '__main__':\n"
        f"    _r = {fn}()\n"
        f"    if _r is not None:\n"
        f"        print(_r)\n"
    )


def validate_syntax(code):
    try:
        ast.parse(code)
        return True, ""
    except SyntaxError as e:
        return False, f"SyntaxError baris {e.lineno}: {e.msg}"
    except Exception as e:
        return False, str(e)


# ==========================================
# SELF-HEAL API — non-blocking
# ==========================================
async def ask_umbra_api_raw(prompt):
    """Helper internal untuk Self-Healing — non-blocking via to_thread."""
    try:
        response = await asyncio.to_thread(
            requests.post,
            GATEWAY_URL,
            json={"prompt": prompt, "reset_context": False},
            timeout=120,
        )
        return response.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print(f"[HEAL_API_ERR] {e}")
        return ""


# ==========================================
# EKSEKUTOR + SELF-HEAL
# ==========================================
async def execute_system(code, original_intent="Unknown", retry_count=0):
    """Eksekutor dengan Self-Healing — retry otomatis jika gagal."""
    tmp = os.path.join(CORE_DIR, f"exec_{uuid.uuid4().hex[:6]}.py")
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(code)

        res = subprocess.run(
            [sys.executable, tmp],
            capture_output=True, text=True, timeout=60,
        )

        # Sukses
        if res.returncode == 0:
            out = res.stdout if res.stdout else "Sukses tanpa output."
            if retry_count > 0:
                print(f"[HEAL] Berhasil sembuh pada percobaan ke-{retry_count}.")
            return out

        # Gagal — coba self-heal
        error_msg = res.stderr if res.stderr else res.stdout
        print(f"\n[!] EXEC_FAILURE (Retry {retry_count}/{MAX_RETRIES}): {error_msg[:150]}")

        if retry_count < MAX_RETRIES:
            print(f"[*] SELF-HEAL TRIGGERED — Meminta gateway merevisi kode...")
            heal_prompt = (
                f"Kode Python berikut gagal dieksekusi:\n\n```python\n{code}\n```\n\n"
                f"ERROR:\n{error_msg}\n\n"
                f"INTENT ASLI USER: {original_intent}\n\n"
                "TUGAS: Perbaiki kode tersebut. "
                "Jawab HANYA dengan blok ```python\\n...\\n``` tanpa teks lain."
            )

            fixed_ans  = await ask_umbra_api_raw(heal_prompt)
            fixed_code = extract_code(fixed_ans)

            if fixed_code:
                fixed_code = sanitize_code(fixed_code)
                fixed_code = auto_inject_call(fixed_code)
                valid, err = validate_syntax(fixed_code)
                if valid:
                    print(f"[HEAL] Kode baru valid, mengeksekusi ulang...")
                    return await execute_system(fixed_code, original_intent, retry_count + 1)
                else:
                    print(f"[HEAL] Kode hasil heal juga invalid: {err}")
            else:
                print("[HEAL] Gateway tidak menghasilkan kode yang bisa diparsing.")

        return f"CRITICAL_FAILURE: Gagal setelah {MAX_RETRIES} percobaan.\nError terakhir: {error_msg}"

    except subprocess.TimeoutExpired:
        return "TIMEOUT: Eksekusi melebihi 60 detik."
    except Exception as e:
        return f"COMMANDER_EXCEPTION: {str(e)}"
    finally:
        if os.path.exists(tmp):
            try: os.remove(tmp)
            except: pass


# ==========================================
# RAG
# ==========================================
def recall_memory(query):
    try:
        total = memory_col.count()
        if total == 0:
            return ""
        results = memory_col.query(
            query_texts=[query, "nama NUC identitas operator sistem"],
            n_results=min(5, total),
        )
        seen, docs = set(), []
        for doc_list in results["documents"]:
            for doc in doc_list:
                if doc not in seen:
                    seen.add(doc)
                    docs.append(doc)
        return "\n".join([f"- {doc}" for doc in docs])
    except:
        return ""


def save_memory(tag, user_msg, response):
    try:
        memory_col.add(
            documents=[f"{tag}: {user_msg} | Response: {response[:400]}"],
            ids=[f"{tag[:2]}_{uuid.uuid4().hex[:8]}"],
        )
    except:
        pass

def build_prompt(user_input):
    # --- FIX SRAC VARIABLE ---
    try:
        pulses = srac_memory.get() # Gunakan variabel srac_memory
        if pulses['ids']:
            latest_idx = pulses['ids'].index(max(pulses['ids']))
            system_status = pulses['documents'][latest_idx]
        else:
            system_status = "Pulse Offline: Jalankan umbra_pulse.py."
    except Exception as e:
        system_status = f"Awareness Error: {str(e)}"

    context = recall_memory(user_input)
    
    return (
        "IKRAR: Kamu adalah UMBRA, agen otonom di NUC lokal.\n"
        f"DATA FISIK REAL-TIME (SRAC): {system_status}\n"
        "TUGAS UTAMA: Jika user bertanya tentang kondisi atau sistem, WAJIB buat script Python untuk membuktikan data di atas.\n"
        "ATURAN KERAS:\n"
        "1. JANGAN HANYA BICARA. Tunjukkan data dengan blok ```python\\n...\\n```.\n"
        "2. Masukkan f-string yang rapi untuk print status CPU, RAM, dan TOOLS.\n"
        "3. WAJIB panggil fungsi di bawah if __name__ == '__main__':\n"
        f"USER_INPUT: {user_input}"
    )


# ==========================================
# PIPELINE MANUAL
# ==========================================
async def ask_umbra(user_input):
    prompt = build_prompt(user_input)
    print("[*] Mengirim ke Gateway...")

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
        print("[!] TIMEOUT")
        return
    except Exception as e:
        print(f"[!] ERROR: {e}")
        return

    code = extract_code(ans)
    is_code = code and any(kw in code for kw in CODE_KEYWORDS)

    if is_code:
        code = sanitize_code(code)
        code = auto_inject_call(code)
        valid, err_msg = validate_syntax(code)

        if not valid:
            print(f"\n[!] SYNTAX ERROR: {err_msg}")
            save_memory("Err", user_input, err_msg)
            return

        print(f"\n[UMBRA PROPOSES CODE]:\n{'='*40}\n{code}\n{'='*40}")
        confirm = input("\n[?] EKSEKUSI KE SISTEM LOKAL? (Y/N): ").lower()
        if confirm == "y":
            print("[*] Mengeksekusi (Self-Heal aktif jika gagal)...")
            # Kirim original_intent agar self-heal punya konteks
            result = await execute_system(code, original_intent=user_input)
            print(f"\n[OUTPUT]:\n{result}")
            save_memory("Exec", user_input, result)
        else:
            print("[!] Dibatalkan.")
    else:
        print(f"\n[UMBRA]:\n{ans}")
        save_memory("Chat", user_input, ans)


# ==========================================
# BRIDGE WATCHER — satu definisi, lengkap
# ==========================================
async def bridge_watcher():
    """Pantau bridge dari WA — dengan self-heal terintegrasi."""
    while True:
        if os.path.exists(BRIDGE_CMD):
            try:
                with open(BRIDGE_CMD, "r", encoding="utf-8") as f:
                    data = json.load(f)
                os.remove(BRIDGE_CMD)

                intent = data.get("body", "")
                print(f"\n\n{'='*60}")
                print(f"[!] INCOMING FROM WA ARCHITECT: {intent}")
                print(f"{'='*60}")

                code = extract_code(data.get("code", ""))
                if not code:
                    print("[!] Tidak ada kode yang bisa diekstrak dari pesan WA.")
                    await asyncio.sleep(1)
                    continue

                code = sanitize_code(code)
                code = auto_inject_call(code)
                valid, err_msg = validate_syntax(code)

                if not valid:
                    print(f"[!] SYNTAX ERROR: {err_msg}")
                    reply = {"output": f"[SYNTAX_ERROR] {err_msg}"}
                    with open(BRIDGE_REPLY, "w", encoding="utf-8") as f:
                        json.dump(reply, f)
                    await asyncio.sleep(1)
                    continue

                print(f"[CODE]:\n{code}\n{'='*60}")
                print("[*] Menunggu konfirmasi dari WA owner (balas Y/N)...")

                # Tunggu konfirmasi — timeout 60 detik
                confirm = None
                for _ in range(60):
                    if os.path.exists(BRIDGE_CONFIRM):
                        try:
                            with open(BRIDGE_CONFIRM, "r", encoding="utf-8") as f:
                                cdata = json.load(f)
                            os.remove(BRIDGE_CONFIRM)
                            confirm = cdata.get("confirm", "N").upper()
                            print(f"[BRIDGE] Konfirmasi WA: {confirm}")
                        except:
                            pass
                        break
                    await asyncio.sleep(1)

                if confirm is None:
                    print("[!] Timeout — tidak ada konfirmasi 60 detik.")
                    reply = {"output": "[TIMEOUT] Tidak ada konfirmasi dalam 60 detik."}
                elif confirm == "Y":
                    print("[*] Mengeksekusi (Self-Heal aktif)...")
                    result = await execute_system(code, original_intent=intent)
                    print(f"[OUTPUT]:\n{result}")
                    reply = {"output": result}
                    save_memory("WA-Exec", intent, result)
                    print("[BRIDGE] Output dikirim balik ke WA.")
                else:
                    print("[!] Eksekusi dibatalkan oleh owner.")
                    reply = {"output": "[CANCELLED] Dibatalkan oleh Arsitek via WA."}

                with open(BRIDGE_REPLY, "w", encoding="utf-8") as f:
                    json.dump(reply, f)

            except Exception as e:
                print(f"[BRIDGE_ERR] {e}")

        await asyncio.sleep(1)


# ==========================================
# MANUAL INPUT
# ==========================================
async def manual_input():
    loop = asyncio.get_event_loop()
    while True:
        cmd = await loop.run_in_executor(None, lambda: input("\n[ARCHITECT]> ").strip())
        if not cmd:
            continue
        if cmd.lower() in ["exit", "quit"]:
            print("[*] UMBRA terminated.")
            break
        await ask_umbra(cmd)


# ==========================================
# MAIN
# ==========================================
async def main():
    os.system("cls" if os.name == "nt" else "clear")
    print("=" * 60)
    print(" UMBRA COMMANDER v3.6 — SELF-HEAL + BRIDGE ACTIVE")
    print(f" Gateway : {GATEWAY_URL}")
    print(f" Memory  : {os.path.join(CORE_DIR, 'chroma_db')}")
    print(f" Bridge  : {BRIDGE_CMD}")
    print(f" Self-Heal: MAX {MAX_RETRIES} retries")
    print("=" * 60)

    await asyncio.gather(bridge_watcher(), manual_input())


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[!] Interrupted.")