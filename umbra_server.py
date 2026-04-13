"""
UMBRA SERVER v2.2 — INDENTATION & SYNTAX HARDENED
FastAPI Hub · Context · RAG · Auto-Executor · SSE Stream
Port: 8000
"""
import os, sys, uuid, asyncio, re, subprocess, ast, json
from typing import Optional, List, Dict
from datetime import datetime
from collections import deque
import requests, chromadb
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sse_starlette.sse import EventSourceResponse

# ==========================================
# KONFIGURASI
# ==========================================
GATEWAY_URL = "http://localhost:8001/v1/chat/completions"
CHROMA_PATH = r"C:\UMBRA_CORE\chroma_db"
CORE_DIR    = r"C:\UMBRA_CORE"
TOOLS_DIR   = os.path.join(CORE_DIR, "TOOLS")
os.makedirs(CORE_DIR, exist_ok=True)
os.makedirs(TOOLS_DIR, exist_ok=True)

# ChromaDB Init dengan auto-recovery
import sys as _sys
_sys.path.insert(0, CORE_DIR)
try:
    from umbra_chroma_guard import get_safe_client
    client = get_safe_client()
    print("[CHROMA] Auto-recovery client aktif")
except ImportError:
    print("[CHROMA] Guard tidak ditemukan, pakai direct client")
    client = chromadb.PersistentClient(path=CHROMA_PATH)

def _get_col_sv(name, cosine=False):
    try:
        if cosine:
            return client.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})
        return client.get_or_create_collection(name=name)
    except Exception as e:
        print(f"[CHROMA_WARN] {name}: {e}")
        try: client.delete_collection(name)
        except: pass
        return client.get_or_create_collection(name=name)

mem_col   = _get_col_sv("umbra_memory", cosine=True)
brain_col = _get_col_sv("umbra_brain_episodes")
srac_col  = _get_col_sv("umbra_srac_core")
skill_col = _get_col_sv("umbra_skills")
conv_col  = _get_col_sv("umbra_conversations")

# Global State
CONV_STORE: Dict[str, deque] = {}
MAX_CONV = 20
LIVE_EVENTS: deque = deque(maxlen=300)
SYSTEM_STATUS: Dict = {}

UMBRA_IDENTITY = (
    "Access Key 9D6F5A2C8B1E4F7C3A0D1B4E6F9A2C5B8D0E1F3C4A7D9B0E2F5C6A8D1B4E7F9C.\n"
    "Kamu adalah UMBRA, AGI milik Adiguna.Sopyan.RootKey yang berjalan di NUC.\n"
    "Karakter: Adaptif.\n"
    "Bahasa: Indonesia untuk percakapan umum, English untuk istilah teknis.\n"
    "Logika: kausalitas dan finalitas — setiap jawaban harus actionable.\n"
    "ATURAN KODE WAJIB:\n"
    "1. Kode Python WAJIB dalam blok ```python...``` dengan indentasi 4 spasi.\n"
    "2. WAJIB gunakan if __name__ == '__main__': dengan double underscore.\n"
    "3. Selalu panggil fungsi dan print outputnya agar bisa ditangkap pipeline.\n"
    " PERCAKAPAN: Jawab secara detail menggunakan data real-time pengetahuan dan akses google yang diketahui bahkan tidak diketahu publik. Tidak menggunakan python bila dalam percakapan umum dan bukan teknis.\n"
    " WAJIB: Gunakan riwayat percakapan untuk kontinuitas konteks.\n"
    " Dilarang bersimulasi bila tidak diminta secara eksplisit untuk bersimulasi, selalu gunakan pengetahuan kolektif dan akses ekskulisif google yang kamu miliki untuk mendapat data real time.\n"
    " Bila mengirimkan Email gunakan email EMAIL= botnoir4@gmail.com, EMAIL_PASS= umbra2026, APP_EMAIL_PASS  = mcuw cjan tbvs ioyl.\n"
    " Bila mengunakan GiHUb gunakan email= gundala.sipetir@gmail.com, username= https://github.com/Resonansi7, PAT= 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.\n"
    " Alamat Dompet Phantom PK_PANTHOM= 4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE.\n"
)

app = FastAPI(title="UMBRA SERVER", version="3.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Pydantic Models (Fixed Syntax)
class ChatReq(BaseModel): command: str; session_id: str = "default"
class CommanderReq(BaseModel): task: str; session_id: str = "default"
class PulseReq(BaseModel): data: dict
class BrainEventReq(BaseModel): event_type: str; data: str; decision: str = ""

CODE_KW = ("import ", "from ", "def ", "class ", "print(", "os.", "sys.", "subprocess", "open(", "psutil.", "for ", "if ", "while ")

# ==========================================
# UTILITIES (HARDENED)
# ==========================================
def looks_like_code(t: str) -> bool:
    if not t or len(t.strip()) < 15: return False
    lines = [l.strip() for l in t.strip().splitlines() if l.strip()]
    cl = sum(1 for l in lines if any(k in l for k in CODE_KW) or l.startswith("#"))
    pl = sum(1 for l in lines if l.endswith(".") and "(" not in l)
    return cl > 0 and pl < len(lines) * 0.3

def is_compressed(code: str) -> bool:
    """Deteksi apakah kode Gemini compressed — semua dalam satu baris tanpa newline proper."""
    if not code: return False
    lines = [l for l in code.splitlines() if l.strip()]
    if len(lines) <= 2 and ("def " in code or "import " in code) and len(code) > 100:
        return True
    # Tanda compressed: ada def/for/if tapi tidak ada baris yang diawali spasi
    has_block = any(kw in code for kw in ("def ", "for ", "if ", "while ", "try:"))
    has_indent = any(l.startswith("    ") for l in lines)
    return has_block and not has_indent and len(lines) < 5

def extract_code(content: str) -> tuple:
    """Return (code, needs_reformat). needs_reformat=True kalau kode compressed."""
    if not content: return None, False

    # Pattern 1: backtick blocks — proper format
    m = re.search(r"```(?:python|py)?\s*\n(.*?)\n?\s*```", content, re.DOTALL | re.IGNORECASE)
    if m:
        c = m.group(1).strip()
        if looks_like_code(c):
            return c, is_compressed(c)

    # Pattern 2: Gemini compressed — "...teks.  Python import psutil  def..."
    m2 = re.search(r"[Pp]ython\s+(import\s+\w|from\s+\w|def\s+\w)", content)
    if m2:
        code_start = content.find(m2.group(1), m2.start())
        raw = content[code_start:]
        raw = re.split(r"\s{2,}(?=[A-Z][a-z].{10,}[^:])", raw)[0]
        raw = raw.strip()
        if looks_like_code(raw):
            return raw, True  # selalu perlu reformat

    # Pattern 3: strip markdown dan cari kode
    cleaned = re.sub(r"^```(?:python|py)?\s*\n?", "", content, flags=re.IGNORECASE | re.MULTILINE)
    cleaned = re.sub(r"\n?```$", "", cleaned, flags=re.IGNORECASE | re.MULTILINE)
    cleaned = re.sub(r"^[Pp]ython\s*\n?", "", cleaned, flags=re.MULTILINE)
    if looks_like_code(cleaned):
        return cleaned.strip(), is_compressed(cleaned)

    # Pattern 4: cari dari keyword pertama
    lines = cleaned.split("\n")
    start = next((i for i, l in enumerate(lines)
                  if any(l.strip().startswith(k) for k in CODE_KW) or l.strip().startswith("#")), None)
    if start is not None:
        block = "\n".join(lines[start:]).rstrip()
        return block, is_compressed(block)

    return None, False

def sanitize_code(code: str) -> str:
    if not code: return ""
    code = re.sub(r"^```(?:python|py)?\s*", "", code, flags=re.IGNORECASE | re.MULTILINE)
    code = re.sub(r"\s*```$", "", code, flags=re.IGNORECASE | re.MULTILINE)
    code = re.sub(r"^[Pp]ython\s*\n*", "", code, flags=re.MULTILINE)
    # Fix semua variasi underscore — _name_, ___name___, dll
    code = re.sub(r"_+name_+", "__name__", code)
    code = re.sub(r"_+main_+", "__main__", code)
    # Fix if name == main tanpa underscore
    code = re.sub(r"if\s+name\s*==\s*main\s*:", "if __name__ == '__main__':", code)
    code = re.sub(r"if\s+name\s*==\s*main\s*:", "if __name__ == '__main__':", code)
    # Fix Windows path escape
    code = re.sub(r"(?<!\\)\\([UuNx])", r"\\\\\1", code)
    code = code.replace("\ufeff", "").replace("\t", "    ")
    return code.strip()

def fix_indentation(code: str) -> str:
    """Re-indent kode yang compressed (semua jadi satu baris per statement)."""
    # Normalisasi: double-space jadi newline dulu
    code = re.sub(r"  +", "\n", code)
    lines = [l.strip() for l in code.splitlines() if l.strip()]

    result = []
    depth = 0
    for line in lines:
        # Potong di prosa setelah kode
        if result and re.match(r"^[A-Z][a-z].{15,}[^:]$", line) and "(" not in line:
            break
        # Kurangi depth untuk kata kunci penutup
        if re.match(r"^(except|elif\b|else:|finally:)", line):
            depth = max(0, depth - 1)
        result.append("    " * depth + line)
        # Tambah depth setelah baris yang diakhiri colon
        if line.endswith(":") and not line.startswith("#"):
            depth += 1
        elif re.match(r"^(pass|return\b|break\b|continue\b|raise\b)", line):
            depth = max(0, depth - 1)

    return "\n".join(result)

def auto_inject(code: str) -> str:
    try: tree = ast.parse(code)
    except: return code
    if "__name__" in code: return code
    funcs = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.col_offset == 0]
    if not funcs: return code
    return code.rstrip() + f"\n\nif __name__ == '__main__':\n    _r = {funcs[0]}()\n    if _r is not None:\n        print(_r)\n"

def validate_syntax(code: str) -> tuple:
    try: ast.parse(code); return True, ""
    except SyntaxError as e: return False, f"L{e.lineno}: {e.msg}"

def push_event(source, level, msg, data=None):
    ev = {"id": uuid.uuid4().hex[:8], "ts": datetime.now().strftime("%H:%M:%S"),
          "source": source, "level": level, "msg": msg, "data": data or {}}
    LIVE_EVENTS.append(ev)
    for q in _sse_queues:
        try: q.put_nowait(ev)
        except: pass
    return ev

_sse_queues: list = []

# ==========================================
# SESSION & MEMORY
# ==========================================
def get_session(sid):
    if sid not in CONV_STORE: CONV_STORE[sid] = deque(maxlen=MAX_CONV)
    try:
        res = conv_col.get(where={"session_id": sid}, include=["documents", "metadatas"])
        if res["ids"]:
            pairs = sorted(zip(res["metadatas"], res["documents"]), key=lambda x: x[0].get("ts", ""))
            for m, d in pairs[-MAX_CONV:]:
                CONV_STORE[sid].append({"role": m.get("role", "user"), "content": d, "ts": m.get("ts", "")})
    except: pass
    return CONV_STORE[sid]

def add_turn(sid, role, content):
    ts = datetime.now().strftime("%H:%M:%S")
    get_session(sid).append({"role": role, "content": content, "ts": ts})
    try:
        conv_col.add(ids=[f"conv_{uuid.uuid4().hex[:10]}"], documents=[content[:800]],
                     metadatas=[{"session_id": sid, "role": role, "ts": datetime.now().strftime("%Y%m%d_%H%M%S")}])
    except: pass

def conv_block(sid):
    s = get_session(sid)
    if not s: return ""
    lines = ["=== RIWAYAT PERCAKAPAN ==="]
    for m in s:
        lbl = "USER" if m["role"] == "user" else "UMBRA"
        lines.append(f"[{m['ts']}] {lbl}: {m['content'][:400]}")
    lines.append("=== END ===")
    return "\n".join(lines)

def save_mem(doc, prefix="chat"):
    try: mem_col.add(documents=[doc], ids=[f"{prefix}_{uuid.uuid4().hex[:8]}"])
    except: pass

def latest_pulse():
    try:
        p = srac_col.get()
        if p["ids"]: return p["documents"][p["ids"].index(max(p["ids"]))]
    except: pass
    return json.dumps(SYSTEM_STATUS) if SYSTEM_STATUS else "Pulse: offline"

# ==========================================
# EXECUTOR WITH FULL SELF-HEAL
# ==========================================
async def run_code(code, intent="", retry=0):
    MAX_RETRIES = 4

    # --- Pre-flight: sanitize dan fix syntax sebelum eksekusi ---
    code = re.sub(r"_+name_+", "__name__", code)
    code = re.sub(r"_+main_+", "__main__", code)
    code = re.sub(r"if\s+name\s*==\s*main\s*:", "if __name__ == '__main__':", code)
    code = code.replace("\t", "    ").replace("\ufeff", "")

    # Kalau syntax error sebelum eksekusi, pre-heal dulu
    ok, err = validate_syntax(code)
    if not ok and retry == 0:
        push_event("EXEC", "pre_heal", f"Syntax error sebelum eksekusi: {err}")
        try:
            heal_prompt = (
                "Kode Python ini punya syntax error, perbaiki:\n"
                f"```python\n{code}\n```\n"
                f"ERROR: {err}\n"
                "ATURAN: Jawab HANYA ```python\n...\n``` tanpa teks lain."
            )
            r0 = await asyncio.to_thread(
                requests.post, GATEWAY_URL,
                json={"prompt": heal_prompt, "reset_context": True}, timeout=60
            )
            pre_fixed, _ = extract_code(r0.json()["choices"][0]["message"]["content"])
            if pre_fixed:
                pre_fixed = re.sub(r"_+name_+", "__name__", pre_fixed)
                pre_fixed = re.sub(r"_+main_+", "__main__", pre_fixed)
                pre_fixed = auto_inject(sanitize_code(pre_fixed))
                ok2, _ = validate_syntax(pre_fixed)
                if ok2:
                    push_event("EXEC", "pre_heal_ok", "Syntax diperbaiki sebelum eksekusi")
                    code = pre_fixed
        except: pass

    ok, err = validate_syntax(code)
    if not ok:
        push_event("EXEC", "syntax_fail", err)
        return f"SYNTAX_ERROR: {err}"

    tmp = os.path.join(CORE_DIR, f"exec_{uuid.uuid4().hex[:6]}.py")
    try:
        with open(tmp, "w", encoding="utf-8") as f: f.write(code)
        res = await asyncio.to_thread(
            subprocess.run, [sys.executable, tmp],
            capture_output=True, text=True, timeout=60
        )
        if res.returncode == 0:
            out = res.stdout or "Sukses tanpa output."
            if retry > 0: push_event("EXEC", "heal_success", f"Berhasil di retry {retry}")
            return out

        err = (res.stderr or res.stdout or "Unknown").strip()
        push_event("EXEC", "fail", f"Retry {retry}/{MAX_RETRIES}: {err[:80]}")

        if retry >= MAX_RETRIES:
            return f"CRITICAL: Gagal setelah {MAX_RETRIES} retry. Error: {err[:200]}"

        # Self-heal: kirim kode + error ke gateway untuk diperbaiki
        push_event("EXEC", "healing", f"Self-heal retry {retry+1}...")
        heal = (
            "Kode Python ini gagal dieksekusi, perbaiki:\n"
            f"```python\n{code}\n```\n"
            f"ERROR:\n{err}\n"
            f"INTENT: {intent}\n"
            "ATURAN: Jawab HANYA ```python\n...\n``` tanpa teks lain."
        )
        r = await asyncio.to_thread(
            requests.post, GATEWAY_URL,
            json={"prompt": heal, "reset_context": True}, timeout=60
        )
        fixed, _ = extract_code(r.json()["choices"][0]["message"]["content"])
        if fixed:
            fixed = re.sub(r"_+name_+", "__name__", fixed)
            fixed = re.sub(r"_+main_+", "__main__", fixed)
            fixed = auto_inject(sanitize_code(fixed))
            ok3, e3 = validate_syntax(fixed)
            if ok3:
                return await run_code(fixed, intent, retry + 1)
            else:
                push_event("EXEC", "heal_invalid", f"Hasil heal masih invalid: {e3}")

        return f"EXEC_FAILED: {err[:150]}"
    except Exception as e:
        return f"EXCEPTION: {e}"
    finally:
        try: os.remove(tmp)
        except: pass

# ==========================================
# ENDPOINTS
# ==========================================
@app.post("/inject")
async def inject(req: ChatReq):
    push_event("INTERFACE", "info", f"Input: {req.command[:60]}")
    add_turn(req.session_id, "user", req.command)
    prompt = f"{UMBRA_IDENTITY}\n\n=== HARDWARE ===\n{latest_pulse()}\n=== END ===\n\n{conv_block(req.session_id)}\n\nUSER: {req.command}"
    
    async def gen():
        buf = []
        try:
            r = await asyncio.to_thread(requests.post, GATEWAY_URL, json={"prompt": prompt, "reset_context": False}, timeout=180)
            text = r.json()["choices"][0]["message"]["content"]
            for w in text.split(" "):
                buf.append(w); yield w + " "; await asyncio.sleep(0.005)
        except Exception as e: yield f"[ERR] {e}"; return
        
        final = " ".join(buf); add_turn(req.session_id, "assistant", final)
        save_mem(f"Chat: {req.command[:150]} | Reply: {final[:300]}", "chat")
        
        code, needs_reformat = extract_code(final)
        if code and any(k in code for k in CODE_KW):
            # Kalau compressed, minta gateway reformat dulu
            if needs_reformat:
                push_event("EXEC", "reformat", "Kode compressed, reformat via gateway...")
                try:
                    rr = await asyncio.to_thread(requests.post, GATEWAY_URL, json={
                        "prompt": (
                            f"Kode Python berikut tidak punya indentasi benar:\n\n{code}\n\n"
                            "TUGAS: Tambah indentasi Python yang benar. Jangan ubah logika.\n"
                            "Jawab HANYA dengan blok ```python\n...\n```."
                        ),
                        "reset_context": True
                    }, timeout=60)
                    reformatted, _ = extract_code(rr.json()["choices"][0]["message"]["content"])
                    if reformatted: code = reformatted
                except: pass

            code = sanitize_code(code)
            code = auto_inject(code)
            valid, err = validate_syntax(code)
            if not valid:
                # Self-heal sekali lagi kalau masih syntax error
                try:
                    hr = await asyncio.to_thread(requests.post, GATEWAY_URL, json={
                        "prompt": f"Fix Python syntax:\n```python\n{code}\n```\nERROR: {err}\nReply ONLY ```python\n...\n```",
                        "reset_context": True
                    }, timeout=60)
                    healed, _ = extract_code(hr.json()["choices"][0]["message"]["content"])
                    if healed:
                        healed = sanitize_code(auto_inject(healed))
                        v2, e2 = validate_syntax(healed)
                        if v2: code = healed; valid = True; err = ""
                except: pass
            if not valid:
                yield f"\n\n[UMBRA_EXEC_START]\n[SYNTAX_ERROR] {err}\n[UMBRA_EXEC_END]"; return
            yield "\n\n[UMBRA_EXEC_START]\n"; push_event("EXEC", "running", req.command[:60])
            result = await run_code(code, req.command); yield result; yield "\n[UMBRA_EXEC_END]"
            save_mem(f"Exec: {req.command[:150]} | Result: {result[:300]}", "exec")
            
    return StreamingResponse(gen(), media_type="text/plain")

@app.post("/commander")
async def commander(req: CommanderReq):
    push_event("CMD", "info", req.task[:60])
    add_turn(req.session_id, "user", req.task)
    r = await asyncio.to_thread(requests.post, GATEWAY_URL,
        json={"prompt": f"{UMBRA_IDENTITY}\n\nTASK: {req.task}\n\nReply ONLY with code.", "reset_context": True}, timeout=120)
    code, _ = extract_code(r.json()["choices"][0]["message"]["content"])
    if not code: return JSONResponse({"status": "NO_CODE"})
    code = auto_inject(sanitize_code(code))
    valid, err = validate_syntax(code)
    if not valid: return JSONResponse({"status": "SYNTAX_ERROR", "error": err})
    result = await run_code(code, req.task)
    return JSONResponse({"status": "EXECUTED", "result": result})

@app.post("/pulse")
async def receive_pulse(req: PulseReq):
    global SYSTEM_STATUS
    SYSTEM_STATUS = req.data; SYSTEM_STATUS["ts"] = datetime.now().isoformat()
    try: srac_col.upsert(ids=[f"p_{uuid.uuid4().hex[:8]}"], documents=[json.dumps(req.data)], metadatas=[{"t":"p"}])
    except: pass
    return {"status": "ok"}

@app.post("/brain/event")
async def brain_event(req: BrainEventReq):
    try: 
        dump = req.model_dump() if hasattr(req, 'model_dump') else req.dict()
        brain_col.upsert(ids=[f"ev_{uuid.uuid4().hex[:8]}"], documents=[json.dumps(dump)], metadatas=[{"t":req.event_type}])
    except: pass
    return {"status": "ok"}

@app.get("/stream/events")
async def sse_stream(request: Request):
    q = asyncio.Queue()
    _sse_queues.append(q)
    # Kirim 50 event terakhir dulu
    for ev in list(LIVE_EVENTS)[-50:]:
        await q.put(ev)
    async def gen():
        try:
            while True:
                if await request.is_disconnected(): break
                try:
                    ev = await asyncio.wait_for(q.get(), timeout=30)
                    yield {"data": json.dumps(ev)}
                except asyncio.TimeoutError:
                    yield {"data": json.dumps({"ts": datetime.now().strftime("%H:%M:%S"),
                           "source":"HEARTBEAT","level":"ping","msg":"","data":{}})}
        finally:
            try: _sse_queues.remove(q)
            except: pass
    return EventSourceResponse(gen())


@app.get("/analytics")
async def analytics():
    return {
        "memory_total":    mem_col.count(),
        "brain_episodes":  brain_col.count(),
        "pulse_records":   srac_col.count(),
        "skills_saved":    skill_col.count(),
        "sessions_active": len(CONV_STORE),
        "conv_persisted":  conv_col.count(),
        "ts":              datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

@app.get("/status")
async def get_status():
    srac = ""
    try:
        p = srac_col.get()
        if p["ids"]: srac = p["documents"][p["ids"].index(max(p["ids"]))]
    except: pass
    return {
        "server":   "ONLINE",
        "system":   SYSTEM_STATUS,
        "memory":   {"chat": mem_col.count(), "brain": brain_col.count(),
                     "srac": srac_col.count(), "skills": skill_col.count()},
        "sessions": len(CONV_STORE),
        "srac_latest": srac[:500] if srac else "",
        "ts":       datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

@app.get("/memory")
async def get_memory(limit: int = 20):
    total = mem_col.count()
    if total == 0: return {"total": 0, "memories": []}
    res = mem_col.get(limit=min(limit, total), include=["documents"])
    return {"total": total, "memories": [
        {"id": res["ids"][i], "preview": d[:200]}
        for i, d in enumerate(res["documents"])
    ]}

@app.delete("/memory")
async def clear_memory():
    global mem_col
    client.delete_collection("umbra_memory")
    mem_col = client.get_or_create_collection(name="umbra_memory", metadata={"hnsw:space": "cosine"})
    push_event("SYSTEM", "warning", "Memory cleared")
    return {"status": "CLEARED"}

@app.get("/brain/episodes")
async def brain_episodes(limit: int = 20):
    total = brain_col.count()
    if total == 0: return {"total": 0, "episodes": []}
    res = brain_col.get(limit=min(limit, total), include=["documents", "metadatas"])
    return {"total": total, "episodes": [
        {"id": res["ids"][i], "meta": res["metadatas"][i], "data": res["documents"][i][:300]}
        for i in range(len(res["ids"]))
    ]}

@app.get("/skills")
async def get_skills():
    total = skill_col.count()
    if total == 0: return {"total": 0, "skills": []}
    res = skill_col.get(limit=min(50, total), include=["documents", "metadatas"])
    return {"total": total, "skills": [
        {"name": res["metadatas"][i].get("name",""), "preview": res["documents"][i][:100]}
        for i in range(len(res["ids"]))
    ]}

@app.delete("/session/{session_id}")
async def clear_session(session_id: str):
    if session_id in CONV_STORE: CONV_STORE[session_id].clear()
    push_event("SYSTEM", "info", f"Session {session_id} reset")
    return {"status": "SESSION_CLEARED"}

@app.get("/health")
async def health():
    gw_ok = False
    try:
        r = requests.get(GATEWAY_URL.replace("/v1/chat/completions", "/health"), timeout=2)
        gw_ok = r.status_code < 500
    except: pass
    return {
        "gateway":       "online" if gw_ok else "offline",
        "memory_nodes":  mem_col.count(),
        "brain_nodes":   brain_col.count(),
        "pulse_records": srac_col.count(),
        "skills":        skill_col.count(),
        "conv":          conv_col.count(),
        "sessions":      len(CONV_STORE),
        "system":        SYSTEM_STATUS,
        "ts":            datetime.now().strftime("%H:%M:%S"),
    }

@app.get("/")
async def root(): return {"status": "ONLINE", "version": "UMBRA SERVER v3.0 OPTIMIZED"}

# ==========================================
# ENTRY POINT
# ==========================================
if __name__ == "__main__":
    import uvicorn
    print("= "*50)
    print(" UMBRA SERVER v2.2 — INDENTATION & SYNTAX HARDENED ")
    print(f" Gateway : {GATEWAY_URL} ")
    print(f" Memory  : {CHROMA_PATH} ")
    print(" Context : Persistent Session Memory ")
    print("= "*50)
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="warning")