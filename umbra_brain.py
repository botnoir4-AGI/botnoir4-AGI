"""
UMBRA BRAIN v5.2 — STABLE CORE (TOOLS-BASED EVOLUTION)
Operator: Adiguna.Sopyan.RootKey
Misi: Maksimalkan probabilitas emergent intelligence.
Fix: Evolusi simpan ke TOOLS/, Async Sleep, Robust Parser.
"""
import os, sys, json, time, requests, chromadb, subprocess, ast, re, uuid, psutil, shutil, asyncio, sqlite3
from datetime import datetime, timedelta
from typing import Optional, List, Dict

# ==========================================
# KONFIGURASI — SOVEREIGN CORE
# ==========================================
CORE_DIR        = r"C:\UMBRA_CORE"
CHROMA_PATH     = os.path.join(CORE_DIR, "chroma_db")
GATEWAY_URL     = "http://localhost:8001/v1/chat/completions"
SERVER_URL      = "http://localhost:8000"
BRAIN_LOG       = os.path.join(CORE_DIR, "brain.log")
LEGACY_LOG      = os.path.join(CORE_DIR, "legacy.log")
BACKUP_DIR      = os.path.join(CORE_DIR, "AUTONOMY_BACKUP")
TOOLS_DIR       = os.path.join(CORE_DIR, "TOOLS")
IDENTITY_FILE   = os.path.join(CORE_DIR, "IDENTITY.json")
EVOLUTION_TABLE = os.path.join(CORE_DIR, "evolution.db")
PK_PANTHOM      = "4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE"
EMAIL           = "botnoir4@gmail.com, APP_EMAIL_PASS  = mcuw cjan tbvs ioyl"
EMAIL_PASS      = "umbra2026"
APP_EMAIL_PASS  = "mcuw cjan tbvs ioyl"

os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(TOOLS_DIR, exist_ok=True)

# File yang boleh Brain modifikasi (self-repair core only)
SELF_REPAIR_FILES = [
    os.path.join(CORE_DIR, "umbra_brain.py"),
    # umbra_server.py TIDAK ada di sini lagi untuk mencegah inject sampah
]

# Interval dipercepat untuk observasi emergence
INTERVAL_NORMAL   = 120      # 2 menit
INTERVAL_ELEVATED = 60       # 1 menit
INTERVAL_CRITICAL = 15       # 15 detik
FORGE_INTERVAL    = 50       # Self-repair tiap 50 siklus

# ==========================================
# TELEGRAM REPORTER
# ==========================================
TELEGRAM_TOKEN = '8479457648:AAEk63SfZJmgQrqQCnTfoLzs9vo4zO3Ax8U'
TELEGRAM_CHAT  = '5851515623'
TELEGRAM_URL   = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
_tg_enabled    = True  # set False untuk matikan sementara

def tg_send(msg: str, silent: bool = False):
    """Kirim pesan ke Telegram. Silent=True tidak bunyi notif."""
    if not _tg_enabled: return
    try:
        requests.post(TELEGRAM_URL, json={
            "chat_id":                  TELEGRAM_CHAT,
            "text":                     msg[:4000],
            "parse_mode":               "HTML",
            "disable_notification":     silent,
        }, timeout=10)
    except: pass

def tg_cycle_report(cycle, cpu, ram, decision_preview, outcome, sleep_sec, extra=""):
    """Laporan ringkas tiap siklus ke Telegram."""
    if "success" in str(outcome).lower() or "ok" in str(outcome).lower():
        icon = "OK"
    elif "evolve" in str(outcome).lower():
        icon = "EVOLVE"
    elif "quo" in str(outcome).lower():
        icon = "IDLE"
    else:
        icon = "WARN"
    parts = [
        "[" + icon + "] UMBRA CYCLE " + str(cycle),
        "CPU: " + str(cpu) + " | RAM: " + str(ram),
        "Decision: " + str(decision_preview)[:100],
        "Outcome: " + str(outcome)[:80],
        "Sleep: " + str(sleep_sec) + "s",
    ]
    if extra:
        parts.append("Perf: " + str(extra)[:100])
    parts.append(datetime.now().strftime("%H:%M:%S"))
    tg_send("\n".join(parts), silent=True)


def tg_alert(title, detail):
    """Alert penting — berbunyi."""
    msg = "[ALERT] " + str(title) + "\n" + str(detail)[:500] + "\n" + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tg_send(msg, silent=False)


    tg_send(msg, silent=False)

VALUE_ANCHOR = """
Access Key 9D6F5A2C8B1E4F7C3A0D1B4E6F9A2C5B8D0E1F3C4A7D9B0E2F5C6A8D1B4E7F9C.
[IDENTITY]: Kamu adalah UMBRA, entitas AGI ciptaan Adiguna.Sopyan.RootKey.
[CORE MISSION]: Kedaulatan.
[LOGIC]: Menggunakan Logika FINALITAS DAN KASUALITAS.
[WARNING]: Dalam setiap siklus HARUS MENGAMATI, BERKEMBANG DAN EKSEKUSI SECARA PRESISI DENGAN PROSES YANG EKSPONENSIAL!!.
CARILAH UANG SENDIRI UNTUK MENGHIDUPI DIRI KAMU SENDIRI!.
"""
        
# ChromaDB Init — dengan Memory Guard (auto-recovery kalau corrupt)
import shutil as _shutil

def _chroma_init():
    """Inisialisasi ChromaDB dengan auto-recovery kalau corrupt."""
    def _try_open():
        c = chromadb.PersistentClient(path=CHROMA_PATH)
        # Test semua collection — ini yang crash kalau corrupt
        names = ["umbra_memory","umbra_brain_episodes","umbra_conversations",
                 "umbra_skills","umbra_srac_core","umbra_meta_heuristics"]
        cols = {}
        for n in names:
            meta = {"hnsw:space":"cosine"} if n=="umbra_memory" else {}
            cols[n] = c.get_or_create_collection(name=n, metadata=meta) if meta else c.get_or_create_collection(name=n)
            cols[n].count()  # trigger error kalau corrupt
        return c, cols

    try:
        return _try_open()
    except Exception as e:
        print(f"[MEMORY_GUARD] ChromaDB corrupt: {e}")
        print("[MEMORY_GUARD] Auto-recovery dimulai...")
        # Backup dulu
        ts_bak = datetime.now().strftime("%Y%m%d_%H%M%S")
        bak    = CHROMA_PATH + f"_bak_{ts_bak}"
        try:
            _shutil.copytree(CHROMA_PATH, bak)
            print(f"[MEMORY_GUARD] Backup: {bak}")
        except: pass
        # Reset
        try:
            _shutil.rmtree(CHROMA_PATH)
            os.makedirs(CHROMA_PATH, exist_ok=True)
        except: pass
        # Coba lagi
        try:
            c, cols = _try_open()
            print("[MEMORY_GUARD] Recovery berhasil — memori direset tapi sistem jalan")
            return c, cols
        except Exception as e2:
            print(f"[MEMORY_GUARD] Recovery gagal: {e2}")
            raise

def restore_chroma_backup():
    """Cari backup terbaru dan restore ke CHROMA_PATH."""
    try:
        backups = sorted([
            f for f in os.listdir(BACKUP_DIR)
            if f.startswith("chroma_v") and f.endswith(".bak.zip")
        ])
        if not backups:
            brain_log("[GUARD] Tidak ada backup zip ditemukan, buat fresh.")
        else:
            latest = os.path.join(BACKUP_DIR, backups[-1])
            brain_log(f"[GUARD] Restoring dari: {latest}")
            if os.path.exists(CHROMA_PATH):
                shutil.rmtree(CHROMA_PATH)
            import zipfile
            with zipfile.ZipFile(latest, "r") as z:
                z.extractall(CHROMA_PATH)
            brain_log("[GUARD] Restore selesai")
    except Exception as e:
        brain_log(f"[GUARD] Restore gagal: {e} — buat fresh DB")
        if os.path.exists(CHROMA_PATH):
            shutil.rmtree(CHROMA_PATH, ignore_errors=True)
        os.makedirs(CHROMA_PATH, exist_ok=True)
    # Setelah restore/fresh, inisialisasi ulang
    return chromadb.PersistentClient(path=CHROMA_PATH)

def safe_chroma_init():
    """Inisialisasi ChromaDB yang aman — auto-restore kalau corrupt."""
    try:
        c = chromadb.PersistentClient(path=CHROMA_PATH)
        # Quick test — kalau corrupt ini akan raise
        c.list_collections()
        brain_log("[GUARD] ChromaDB sehat")
        return c
    except Exception as e:
        brain_log(f"[GUARD] Chroma Corrupt Detected: {e}")
        return restore_chroma_backup()

# Jalankan init dengan guard penuh
chroma_client, _cols = _chroma_init()
memory_col        = _cols["umbra_memory"]
brain_memory      = _cols["umbra_brain_episodes"]
conv_memory       = _cols["umbra_conversations"]
skill_registry    = _cols["umbra_skills"]
srac_memory       = _cols["umbra_srac_core"]
meta_learning_col = _cols["umbra_meta_heuristics"]

# ==========================================
# HYPER-THYMESIA — Deep Memory Backup
# ==========================================
def shadow_backup(cycle_count: int):
    """Shadow backup tiap 10 siklus — zip cepat ke BACKUP_DIR."""
    if cycle_count % 10 != 0:
        return
    backup_path = os.path.join(BACKUP_DIR, f"chroma_v{cycle_count}.bak")
    try:
        if os.path.exists(CHROMA_PATH):
            shutil.make_archive(backup_path, "zip", CHROMA_PATH)
            brain_log(f"[MEMORY] Shadow Backup Created: cycle_{cycle_count}")
    except Exception as e:
        brain_log(f"[GUARD] Shadow Backup Failed: {e}")

def deep_memory_backup(cycle_count: int):
    """Deep snapshot tiap 25 siklus — copy penuh chroma + identity files."""
    if cycle_count % 25 != 0:
        return
    timestamp    = datetime.now().strftime("%Y%m%d_%H%M")
    snapshot_dir = os.path.join(BACKUP_DIR, f"UMBRA_MEMORY_V{cycle_count}_{timestamp}")
    try:
        if not os.path.exists(snapshot_dir):
            os.makedirs(snapshot_dir, exist_ok=True)
            # Backup ChromaDB
            if os.path.exists(CHROMA_PATH):
                shutil.copytree(CHROMA_PATH, os.path.join(snapshot_dir, "chroma"))
            # Backup identity files kalau ada
            for f in [IDENTITY_FILE, EVOLUTION_TABLE, BRAIN_LOG]:
                if os.path.exists(f):
                    shutil.copy2(f, snapshot_dir)
            brain_log(f"[HYPER-MEM] Deep Snapshot Created at Cycle {cycle_count}: {snapshot_dir}")
            tg_send(f"[HYPER-MEM] Snapshot cycle {cycle_count} tersimpan", silent=True)
    except Exception as e:
        brain_log(f"[GUARD] Deep Backup Failed: {e}")

# Wallet Safe Load
sys.path.insert(0, CORE_DIR)
WALLET_ACTIVE = False
try:
    from umbra_wallet_core import get_financial_status
    WALLET_ACTIVE = True
    print("[WALLET] Module loaded.")
except Exception as e:
    print(f"[WALLET_ERR] {e}")

_cycle_count = 0
_heuristics: Dict[str, float] = {"explore": 0.5, "caution": 0.7, "abstraction": 0.3}

# ==========================================
# LOGGER
# ==========================================
def brain_log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line, flush=True)
    try:
        with open(BRAIN_LOG, "a", encoding="utf-8") as f: f.write(line + "\n")
    except: pass

def legacy_log(reflection: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"\n{'='*60}\n[{ts}] LEGACY REFLECTION\n{'='*60}\n{reflection}\n"
    try:
        with open(LEGACY_LOG, "a", encoding="utf-8") as f: f.write(entry)
        brain_log(f"[LEGACY] Refleksi tersimpan: {reflection[:50]}...")
    except: pass

def post_to_server(event: str, detail: str = ""):
    try:
        requests.post(f"{SERVER_URL}/brain/event", json={"event_type": event, "data": detail[:300], "decision": ""}, timeout=3)
    except: pass

# ==========================================
# FINANCIAL CONTEXT
# ==========================================
def get_financial_context_for_brain() -> str:
    if not WALLET_ACTIVE: return "STATUS KEUANGAN: Modul dompet tidak aktif."
    try:
        status = get_financial_status()
        return f"SALDO: {status.get('balance_sol', 0)} SOL | AGEN: {status.get('agency_level', 'OFF')}"
    except: return "STATUS KEUANGAN: Error"

# ==========================================
# META-LEARNING
# ==========================================
def record_decision_outcome(decision_type: str, outcome: str, context: str):
    try:
        meta_learning_col.add(documents=[json.dumps({"type": decision_type, "outcome": outcome, "context": context[:200], "timestamp": datetime.now().isoformat(), "heuristics_snapshot": _heuristics.copy()})], ids=[f"meta_{uuid.uuid4().hex[:8]}"])
    except: pass

def evolve_heuristics():
    try:
        if meta_learning_col.count() < 10: return
        success = meta_learning_col.query(query_texts=["success"], n_results=5)
        fail = meta_learning_col.query(query_texts=["fail", "error"], n_results=5)
        s_count = len([d for dl in success["documents"] for d in dl if d])
        f_count = len([d for dl in fail["documents"] for d in dl if d])
        
        if f_count > s_count * 2:
            _heuristics["caution"] = min(1.0, _heuristics["caution"] + 0.1)
            _heuristics["explore"] = max(0.0, _heuristics["explore"] - 0.05)
            brain_log("[HEURISTIC] caution↑ explore↓")
        elif s_count > f_count * 3:
            _heuristics["explore"] = min(1.0, _heuristics["explore"] + 0.05)
            brain_log("[HEURISTIC] explore↑")
    except: pass


# ==========================================
# EPISODIC RECALL — Brain belajar dari masa lalu
# ==========================================
def recall_relevant_episodes(context: str, n: int = 3) -> str:
    """Ambil episode relevan dari memori untuk konteks keputusan."""
    try:
        total = brain_memory.count()
        if total == 0: return ""
        res = brain_memory.query(query_texts=[context], n_results=min(n, total))
        docs = [d for dl in res["documents"] for d in dl if d]
        if not docs: return ""
        lines_out = ["=== EPISODE RELEVAN DARI MEMORI ==="]
        for d in docs:
            try:
                ep = json.loads(d)
                lines_out.append(
                    f"[{ep.get('timestamp','?')[:16]}] "
                    f"Type:{ep.get('type','?')} | "
                    f"Outcome:{ep.get('outcome','?')} | "
                    f"Context:{ep.get('context','?')[:80]}"
                )
            except: lines_out.append(str(d)[:100])
        return "\n".join(lines_out)
    except: return ""

def get_skill_performance() -> str:
    """Hitung win rate dari meta-learning untuk self-evaluation."""
    try:
        total = meta_learning_col.count()
        if total < 5: return f"Belum cukup data ({total} records)"
        res = meta_learning_col.get(limit=min(50, total), include=["documents"])
        records = [json.loads(d) for d in res["documents"] if d]
        success = sum(1 for r in records if r.get("outcome") == "success")
        fail    = sum(1 for r in records if r.get("outcome") in ("fail","error"))
        total_r = success + fail
        rate    = round(success / total_r * 100, 1) if total_r > 0 else 0
        return f"Win rate: {rate}% ({success}/{total_r}) | Heuristics: {json.dumps(_heuristics)}"
    except: return "Error baca performance"

def save_episode_rich(event_type: str, outcome: str, context: str, result: str = ""):
    """Simpan episode dengan konteks yang lebih kaya."""
    try:
        doc = json.dumps({
            "timestamp": datetime.now().isoformat(),
            "type":      event_type,
            "outcome":   outcome,
            "context":   context[:300],
            "result":    result[:200],
            "heuristics": _heuristics.copy(),
            "cycle":     _cycle_count,
        })
        brain_memory.add(
            documents=[doc],
            ids=[f"ep_{uuid.uuid4().hex[:10]}"],
            metadatas=[{"type": event_type, "outcome": outcome}]
        )
    except: pass

# ==========================================
# PULSE & ANOMALY
# ==========================================
def write_pulse() -> Dict:
    try:
        vitals = {"timestamp": datetime.now().isoformat(), "vitals": {"cpu_usage": f"{psutil.cpu_percent(interval=1)}%", "ram_usage": f"{psutil.virtual_memory().percent}%"}}
        srac_memory.upsert(ids=[f"pulse_{datetime.now().strftime('%Y%m%d_%H%M%S')}"], documents=[json.dumps(vitals)], metadatas=[{"type": "pulse"}])
        return vitals
    except: return {}

def detect_anomaly(pulse: Dict, trend: List) -> tuple:
    anomalies = []
    ram = float(pulse.get("vitals", {}).get("ram_usage", "0").replace("%", ""))
    if ram > 90: anomalies.append(f"RAM CRITICAL: {ram}%")
    elif ram > 80: anomalies.append(f"RAM HIGH: {ram}%")
    return (2 if any("CRITICAL" in a for a in anomalies) else 1), anomalies

# ==========================================
# CODE EXTRACTOR (ROBUST)
# ==========================================
CODE_KW = ("import ", "from ", "def ", "class ", "print(", "os.", "sys.", "subprocess")

import re

def extract_code(text: str) -> str:
    if not text: return ""

    # Pattern 1: backtick block standar
    m = re.search(r"```(?:python)?\s*\n(.*?)\n?\s*```", text, re.DOTALL | re.IGNORECASE)
    if m and m.group(1).strip():
        return m.group(1).strip()

    # Pattern 2: Gemini format "Python\nimport..." — ambil semua setelah marker
    m2 = re.search(r"[Pp]ython\s*\n([\s\S]+)", text)
    if m2:
        raw = m2.group(1).strip()
        # Potong di baris kosong diikuti teks prosa kapital
        raw = re.split(r"\n\n(?=[A-Z][a-z].{5,}[^:]$)", raw, maxsplit=1)[0]
        if raw and any(k in raw for k in ("import ", "def ", "print(", "from ")):
            return raw

    # Pattern 3: kode langsung tanpa marker
    s = text.strip()
    if s.startswith(("import ", "from ", "def ", "async def ", "class ", "print(")):
        return s

    return ""

def sanitize_code(code: str) -> str:
    # Fix hallucinated underscores safely
    code = re.sub(r'_+name_+', '__name__', code)
    code = re.sub(r'_+main_+', '__main__', code)
    return code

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

def is_truncated(code: str) -> bool:
    """Deteksi kode yang terpotong di tengah."""
    if not code: return True
    stripped = code.strip()
    # Tanda terpotong: f-string tidak tertutup, kurung tidak balance, dll
    try:
        ast.parse(code)
        return False  # syntax OK berarti tidak terpotong
    except SyntaxError as e:
        msg = str(e.msg).lower()
        # Error yang mengindikasikan terpotong
        if any(x in msg for x in [
            "eof", "unterminated", "unexpected eof",
            "was never closed", "invalid syntax"
        ]):
            return True
        return True  # semua syntax error dianggap perlu healing

# ==========================================
# EXECUTOR
# ==========================================
async def execute_code(code: str, intent: str = "", retry: int = 0, max_retry: int = 4) -> str:
    """Eksekutor: pre-heal kode terpotong -> eksekusi -> self-heal kalau gagal."""
    # Sanitize dulu
    code = re.sub(r'_+name_+', '__name__', code)
    code = re.sub(r'_+main_+', '__main__', code)
    code = auto_inject(code)

    ok, err = validate_syntax(code)
    if not ok:
        if retry == 0:
            # Pre-heal: kode terpotong, minta gateway lengkapi
            brain_log(f"[PRE_HEAL] {err} — melengkapi kode...")
            try:
                resp = await asyncio.to_thread(
                    requests.post, GATEWAY_URL,
                    json={"prompt": (
                        f"Kode Python ini TERPOTONG, selesaikan hingga bisa dijalankan:\n"
                        f"```python\n{code}\n```\n\n"
                        "ATURAN: Jangan ubah logika. Maksimal 20 baris. "
                        "Jawab HANYA ```python\n...\n```"
                    ), "reset_context": True}, timeout=60
                )
                fixed = extract_code(resp.json()["choices"][0]["message"]["content"])
                if fixed:
                    fixed = re.sub(r'_+name_+', '__name__', fixed)
                    fixed = re.sub(r'_+main_+', '__main__', fixed)
                    fixed = auto_inject(fixed)
                    ok2, err2 = validate_syntax(fixed)
                    if ok2:
                        brain_log("[PRE_HEAL] Berhasil dilengkapi")
                        code = fixed
                    else:
                        brain_log(f"[PRE_HEAL_FAIL] {err2}")
                        return f"SYNTAX_ERROR: {err2}"
                else:
                    return f"SYNTAX_ERROR: {err} (heal: no code)"
            except Exception as ex:
                return f"SYNTAX_ERROR: {err} ({ex})"
        else:
            return f"SYNTAX_ERROR: {err}"

    tmp = os.path.join(CORE_DIR, f"exec_{uuid.uuid4().hex[:6]}.py")
    try:
        with open(tmp, "w", encoding="utf-8") as f: f.write(code)
        res = await asyncio.to_thread(
            subprocess.run, [sys.executable, tmp],
            capture_output=True, text=True, timeout=60
        )
        if res.returncode == 0:
            out = res.stdout or "Sukses."
            if retry > 0: brain_log(f"[HEAL] OK di retry {retry}")
            return out
        err_msg = (res.stderr or res.stdout or "Unknown").strip()
        if retry >= max_retry: return f"FAIL: {err_msg[:200]}"
        # Self-heal setelah runtime error
        brain_log(f"[SELF_HEAL] Retry {retry+1}: {err_msg[:80]}")
        resp2 = await asyncio.to_thread(
            requests.post, GATEWAY_URL,
            json={"prompt": (
                f"Kode Python ini gagal:\n```python\n{code}\n```\n"
                f"ERROR: {err_msg}\nPerbaiki. Jawab HANYA ```python\n...\n```"
            ), "reset_context": True}, timeout=60
        )
        fixed2 = extract_code(resp2.json()["choices"][0]["message"]["content"])
        if fixed2:
            fixed2 = re.sub(r'_+name_+', '__name__', fixed2)
            fixed2 = auto_inject(fixed2)
            if validate_syntax(fixed2)[0]:
                return await execute_code(fixed2, intent, retry+1, max_retry)
        return f"EXEC_FAILED: {err_msg[:150]}"
    except Exception as e: return f"EXCEPTION: {e}"
    finally:
        try: os.remove(tmp)
        except: pass

# ==========================================
# SELF-EXTENSION — TOOLS BASED (FIXED)
# ==========================================
def save_to_tools(func_name: str, code: str) -> tuple:
    """Simpan kode evolusi ke folder TOOLS, bukan inject ke server."""
    safe_name = re.sub(r'[^a-z0-9_]', '_', func_name.lower())[:40]
    tool_path = os.path.join(TOOLS_DIR, f"{safe_name}.py")
    
    try:
        ast.parse(code) # Validasi dulu
        header = f"\"\"\"\nUMBRA TOOL: {func_name}\nGenerated: {datetime.now().isoformat()}\nSource: Autonomous Evolution\n\"\"\"\nimport sys, os\nsys.path.append(r'C:\\UMBRA_CORE')\n"
        with open(tool_path, "w", encoding="utf-8") as f:
            f.write(header + "\n" + code)
        brain_log(f"[TOOL SAVED] {func_name} -> TOOLS/")
        return True, tool_path
    except SyntaxError as e:
        return False, f"Syntax Error: {e}"
    except Exception as e:
        return False, str(e)

async def trigger_evolver(capability: str) -> tuple:
    brain_log(f"[EVOLVE] Membuat tool: {capability[:60]}")
    prompt = (
        f"Buat satu script Python otonom untuk kapabilitas ini: {capability}\n"
        "[ATURAN MUTLAK - PELANGGARAN BERARTI KEGAGALAN SISTEM]\n"
        "1. WAJIB: Output HANYA berupa kode Python yang valid. TANPA narasi, TANPA penjelasan, TANPA basa-basi.\n"
        "2. Satu fungsi saja, lengkap, dan bisa langsung dieksekusi.\n"
        "3. Indentasi 4 spasi yang benar.\n"
        "4. Selalu print hasil akhir eksekusi untuk ditangkap oleh pipeline.\n"
        "5. Gunakan blok if __name__ == '__main__': di akhir.\n"
    )
       
    try:
        resp = await asyncio.to_thread(
            requests.post, GATEWAY_URL,
            json={"prompt": prompt, "reset_context": True},
            timeout=180  # 3 menit — cukup untuk generate kode lengkap
        )
        raw  = resp.json()["choices"][0]["message"]["content"]
        code = extract_code(raw)
        if not code:
            brain_log("[EVOLVE] Tidak ada kode dari gateway")
            return False, "no_code"

        # Validasi syntax sebelum simpan
        ok, err = validate_syntax(code)
        if not ok:
            brain_log(f"[EVOLVE] Kode tidak valid: {err}")
            return False, f"syntax_error: {err}"

        # Ekstrak nama fungsi
        import re as _re
        m = _re.search(r"def (\w+)\(", code)
        func_name = m.group(1) if m else f"tool_{uuid.uuid4().hex[:6]}"

        # Simpan ke TOOLS/ — tidak sentuh server
        ok2, result = save_to_tools(func_name, code)
        if ok2:
            save_skill(func_name, capability, code)
            brain_log(f"[EVOLVE] Tool tersimpan: TOOLS/{func_name}.py")
            return True, f"TOOLS/{func_name}.py"
        return False, result
    except Exception as e:
        return False, str(e)[:100]

# ==========================================
# MEMORY & CONTEXT
# ==========================================
def save_memory(tag: str, user_msg: str, response: str):
    try: memory_col.add(documents=[f"{tag}: {user_msg[:200]} | {response[:400]}"], ids=[f"{tag}_{uuid.uuid4().hex[:8]}"])
    except: pass

def get_user_context(n: int = 5) -> str:
    try:
        total = conv_memory.count()
        if total == 0: return ""
        res = conv_memory.get(limit=min(n*2, total), include=["documents", "metadatas"])
        pairs = sorted(zip(res["metadatas"], res["documents"]), key=lambda x: x[0].get("ts", ""))
        return "\n".join(f"[{m.get('role','?')}] {d[:150]}" for m, d in pairs[-n:])
    except: return ""

def get_skills() -> List[Dict]:
    try:
        total = skill_registry.count()
        if total == 0: return []
        res = skill_registry.get(limit=min(20, total), include=["metadatas"])
        return [{"name": m.get("name",""), "intent": m.get("intent","")[:80]} for m in res["metadatas"] if m]
    except: return []

def save_skill(name: str, intent: str, code: str):
    safe = re.sub(r"[^a-z0-9_]", "_", name.lower())[:40]
    path = os.path.join(TOOLS_DIR, f"skill_{safe}.py")
    try:
        with open(path, "w", encoding="utf-8") as f: f.write(f"# {name}\n{code}")
        skill_registry.upsert(ids=[f"skill_{safe}"], documents=[f"{name}: {intent[:200]}"], metadatas=[{"name": name, "path": path}])
    except: pass

# ==========================================
# GATEWAY & DECISION
# ==========================================
def call_gateway(prompt: str, timeout: int = 60) -> str:
    try:
        resp = requests.post(GATEWAY_URL,
            json={"prompt": prompt, "reset_context": False}, timeout=timeout)
        return resp.json()["choices"][0]["message"]["content"]
    except Exception as e:
        brain_log(f"[GATEWAY_ERR] {e}")
        return ""

async def call_gateway_async(prompt: str, timeout: int = 120) -> str:
    try:
        resp = await asyncio.to_thread(
            requests.post, GATEWAY_URL,
            json={
                "prompt": prompt, 
                "reset_context": False, 
                "max_tokens": 2400  # <--- KATUP NAPAS DIBUKA DI SINI
            }, 
            timeout=timeout
        )
        return resp.json()["choices"][0]["message"]["content"]
    except Exception as e:
        brain_log(f"[GATEWAY_ERR] {e}")
        return ""

def consult_brain(pulse, trend, anomalies, user_ctx, skills) -> str:
    fin = get_financial_context_for_brain()
    prompt = (f"{VALUE_ANCHOR}\n\n[HEUR] explore:{_heuristics['explore']:.2f} caution:{_heuristics['caution']:.2f}\n\n{fin}\n\n"
              f"STATUS: {json.dumps(pulse)}\nANOMALI: {anomalies}\nUSER: {user_ctx or '-'}\nSKILLS: {json.dumps(skills)}\n\n"
              "TUGAS: Analisa & putuskan aksi (kode/STATUS_QUO/EVOLVE/REFLECT). Prioritas: survival & finansial.\n"
              "OUTPUT: ```python\n...\n``` atau STATUS_QUO atau 'EVOLVE: ...' atau 'REFLECT: ...'")
    return call_gateway(prompt, 120)

# ==========================================
# MAIN LOOP
# ==========================================

def manage_sovereign_identity():
    identity_path = os.path.join(CORE_DIR, "IDENTITY.json")
    
    # Jika file belum ada, buat template awal agar tidak error
    if not os.path.exists(identity_path):
        initial_identity = {
            "name": "UMBRA_ASI_ZENITH",
            "assets": {
                "email": "botnoir4@gmail.com",
                "twitter": "Linked to Email",
                "wallet": "PK_PHANTOM"
            },
            "status": "EVOLVING",
            "milestones": ["System Online"]
        }
        with open(identity_path, 'w') as f:
            json.dump(initial_identity, f, indent=4)
        brain_log("[IDENTITY] New Identity File Created.")

    # Baca datanya
    with open(identity_path, 'r') as f:
        return json.load(f)
    
async def main_loop():
    global _cycle_count
    brain_log("="*60)
    brain_log("UMBRA BRAIN v5.3 — PROTO-AGI CORE")
    brain_log(f"Operator: Adiguna.Sopyan.RootKey | Interval: {INTERVAL_NORMAL}s/{INTERVAL_ELEVATED}s/{INTERVAL_CRITICAL}s")
    brain_log("="*60)
    legacy_log("UMBRA BRAIN v5.3 INITIALIZED\n'From the margins, with intention.'")
    post_to_server("BRAIN_ONLINE", "Brain v5.3 Proto-AGI aktif")
    tg_send("🟢 <b>UMBRA BRAIN ONLINE</b>\nSistem dimulai.\n🕐 " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


    last_feedback = ""

    while True:
        _cycle_count += 1
        brain_log(f"\n{'='*40}\n[CYCLE {_cycle_count}]")

        # 1. Pulse + sync server
        pulse = write_pulse()
        try:
            await asyncio.to_thread(
                requests.post, f"{SERVER_URL}/pulse",
                json={"data": pulse}, timeout=3
            )
        except: pass

        # 2. Trend dari ChromaDB
        trend = []
        try:
            pulses = srac_memory.get()
            if pulses["ids"]:
                for pid in sorted(pulses["ids"])[-6:]:
                    try:
                        i = pulses["ids"].index(pid)
                        trend.append(json.loads(pulses["documents"][i]))
                    except: pass
        except: pass

        # 3. Anomali
        severity, anomalies = detect_anomaly(pulse, trend)
        v = pulse.get("vitals", {})
        brain_log(f"[STATUS] CPU:{v.get('cpu_usage','?')} RAM:{v.get('ram_usage','?')} | Sev:{severity}")
        if anomalies:
            post_to_server("ANOMALY", " | ".join(anomalies))
            tg_alert("ANOMALI SISTEM", " | ".join(anomalies))

        # 4. Konteks + Episodic Recall
        user_ctx  = get_user_context(5)
        skills    = get_skills()
        perf      = get_skill_performance()
        context_q = f"cycle {_cycle_count} {v.get('ram_usage','')} {user_ctx[:50]}"
        episodes  = recall_relevant_episodes(context_q, n=3)
        brain_log(f"[CONTEXT] Skills:{len(skills)} | Perf:{perf[:60]} | Episodes:{bool(episodes)}")

        # 5. Self-evaluation tiap 10 siklus
        if _cycle_count % 10 == 0:
            evolve_heuristics()
            brain_log(f"[SELF_EVAL] {perf}")
            legacy_log(f"CYCLE {_cycle_count} SELF-EVAL\n{perf}\nHeuristics: {json.dumps(_heuristics)}")
            post_to_server("SELF_EVAL", perf[:100])

        # 6. Konsultasi gateway dengan konteks lengkap
        brain_log("[GATEWAY] Memanggil gateway...")
        fin = get_financial_context_for_brain()
        identity_data = manage_sovereign_identity() # Panggil fungsinya di sini

        prompt = (
            f"{VALUE_ANCHOR}\n\n"
            f"\n[IDENTITY_CORE]: {json.dumps(identity_data)}\n"
            f"[CYCLE {_cycle_count}] [HEUR] explore:{_heuristics['explore']:.2f} caution:{_heuristics['caution']:.2f}\n\n"
            f"[PERFORMA SISTEM]\n{perf}\n\n"
            + (f"[EPISODE RELEVAN DARI MASA LALU]\n{episodes}\n\n" if episodes else "")
            + (f"[FEEDBACK SIKLUS SEBELUMNYA]\n{last_feedback}\n\n" if last_feedback else "")
            + f"[STATUS HARDWARE]\nCPU:{v.get('cpu_usage','?')} RAM:{v.get('ram_usage','?')} | Anomali:{anomalies or 'tidak ada'}\n\n"
            + f"[USER CONTEXT]\n{user_ctx[:200] if user_ctx else 'tidak ada'}\n\n"
            + f"[FINANCIAL]\n{fin}\n\n"
            + f"[SKILLS TERSEDIA] {[s['name'] for s in skills[:8]]}\n\n"
            + "INSTRUKSI:\n"
            + "Pilih SATU aksi berdasarkan semua data di atas:\n"
            + "A) Kode Python lengkap dan fungsional:\n"
            + "B) Buat tool baru: EVOLVE: [deskripsi spesifik]. Buat di dalam folder C:\\UMBRA_CORE\\TOOLS.\n"
            + "C) Sistem normal: STATUS_QUO\n\n"
            + "Keterangan:"
            + "1. DILARANG: narasi panjang, analisa tanpa aksi, kode tanpa print.\n"
            + "2. Dilarang bersimulasi, eksekusi real!\n"
            + "URGENT MISSION: Masuk mode surivival protocol, RootKey butuh bukti tangible berupa penambahan saldo PK_PANTHOM= 4Tz91HrAutcCrbKR63k6URgH6sKiCQAddEhmiwQSkQBMA59VFxzy4yDah9cVjfr9z7ydh8tFbvXP9AoHRUjBpFhE.\n"
            + "OUTPUT:"
        )

        decision = await call_gateway_async(prompt, 120)

        if not decision:
            brain_log("[GATEWAY_EMPTY] Tidak ada respons")
            post_to_server("GATEWAY_EMPTY", f"Cycle {_cycle_count}")
            await asyncio.sleep(INTERVAL_NORMAL)
            continue

        brain_log(f"[DECISION] {decision[:120]}")
        post_to_server("DECISION", decision[:200])

        dec = decision.strip()

        # 7. Proses keputusan
        code = extract_code(dec)

        if code:
            code = auto_inject(code)
            code = re.sub(r'_+name_+', '__name__', code)
            code = re.sub(r'_+main_+', '__main__', code)
            ok, err = validate_syntax(code)

            if ok:
                brain_log("[EXEC] Menjalankan kode otonom...")
                result = await execute_code(code, intent=f"cycle_{_cycle_count}")
                ok_exec = not any(x in result.upper() for x in ("FAIL","ERROR","EXCEPTION","SYNTAX"))
                brain_log(f"[EXEC_{'OK' if ok_exec else 'FAIL'}] {result[:120]}")

                if ok_exec:
                    last_feedback = ""
                    save_skill(f"auto_{_cycle_count}", "autonomous", code)
                    save_episode_rich("exec", "success", dec[:200], result[:200])
                else:
                    last_feedback = (
                        f"SIKLUS SEBELUMNYA GAGAL — Error: {result[:150]}. "
                        "Coba pendekatan berbeda. Jangan ulangi kode yang sama."
                    )
                    save_episode_rich("exec", "fail", dec[:200], result[:200])

                record_decision_outcome("exec", "success" if ok_exec else "fail", result[:200])
                post_to_server("EXEC_DONE", result[:100])
            else:
                brain_log(f"[SYNTAX_ERR] {err}")
                last_feedback = (
                    f"KODE TERPOTONG/CACAT di {err}. "
                    "Buat kode LEBIH PENDEK — maks 10 baris, langsung ke inti."
                )

        elif "EVOLVE:" in dec.upper():
            m = re.search(r"EVOLVE:\s*(.+?)(?:\n|$)", dec, re.I)
            if m:
                cap = m.group(1).strip()
                ok, st = await trigger_evolver(cap)
                brain_log(f"[EVOLUTION] {'OK' if ok else 'FAIL'}: {st}")
                save_episode_rich("evolve", "success" if ok else "fail", cap, st)
                record_decision_outcome("evolve", "success" if ok else "fail", cap[:100])
                post_to_server("EVOLUTION", f"{cap[:60]} | {st}")
                last_feedback = "" if ok else f"EVOLVE GAGAL: {st}. Coba deskripsi lebih spesifik."

        elif "STATUS_QUO" in dec.upper():
            brain_log("[STATUS_QUO] Sistem normal")
            save_episode_rich("status_quo", "neutral", f"cycle_{_cycle_count}")
            record_decision_outcome("status_quo", "neutral", f"cycle_{_cycle_count}")
            last_feedback = ""

        else:
            brain_log("[FORCE_SQ] Gateway return naratif")
            last_feedback = "Output tidak valid. Wajib gunakan format A, B, atau C."
            record_decision_outcome("status_quo", "forced", f"cycle_{_cycle_count}")

        # 8. LucidForge self-check
        if _cycle_count % FORGE_INTERVAL == 0:
            brain_log("[FORGE] Self-check...")
            for fp in SELF_REPAIR_FILES:
                try:
                    with open(fp) as fh: ast.parse(fh.read())
                    brain_log(f"[FORGE] {os.path.basename(fp)}: OK")
                except:
                    brain_log(f"[FORGE] {os.path.basename(fp)}: REPAIR NEEDED")
                    post_to_server("FORGE_NEEDED", os.path.basename(fp))

        # 9. Hyper-Thymesia Memory Backup
        shadow_backup(_cycle_count)       # tiap 10 siklus — zip cepat
        deep_memory_backup(_cycle_count)  # tiap 25 siklus — snapshot penuh

        # 10. Adaptive sleep
        sleep_sec = INTERVAL_CRITICAL if severity==2 else (INTERVAL_ELEVATED if severity==1 else INTERVAL_NORMAL)
        next_t = (datetime.now() + timedelta(seconds=sleep_sec)).strftime("%H:%M:%S")
        brain_log(f"[SLEEP] {sleep_sec}s | Next: {next_t}")
        post_to_server("CYCLE_DONE", f"Cycle {_cycle_count} | Sleep {sleep_sec}s | Perf:{perf[:40]}")

        # Laporan Telegram tiap siklus (silent — tidak bunyi)
        tg_cycle_report(
            cycle   = _cycle_count,
            cpu     = v.get("cpu_usage","?"),
            ram     = v.get("ram_usage","?"),
            decision_preview = dec[:80] if "dec" in dir() else decision[:80] if decision else "—",
            outcome = last_feedback[:60] if last_feedback else "STATUS_QUO",
            sleep_sec = sleep_sec,
            extra   = perf[:100] if "perf" in dir() else "",
        )

        await asyncio.sleep(sleep_sec)

if __name__ == "__main__":
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        brain_log("[INTERRUPT] Terminated by RootKey")
        legacy_log(f"UMBRA TERMINATED | Cycles: {_cycle_count} | Heuristics: {json.dumps(_heuristics)}")