"""
UMBRA BRAIN v4.0 — SOVEREIGN CORE
Konsolidasi: Pulse + Commander + LucidForge + Evolver → SATU BRAIN
"""
import os, sys, json, time, requests, chromadb, subprocess, ast, re, hashlib, shutil, uuid
from datetime import datetime, timedelta

# ==========================================
# KONFIGURASI
# ==========================================
CORE_DIR        = r"C:\UMBRA_CORE"
CHROMA_PATH     = os.path.join(CORE_DIR, "chroma_db")
GATEWAY_URL     = "http://localhost:8001/v1/chat/completions"
SERVER_URL      = "http://localhost:8000"
BRAIN_LOG       = os.path.join(CORE_DIR, "brain.log")
BACKUP_DIR      = os.path.join(CORE_DIR, "AUTONOMY_BACKUP")
TOOLS_DIR       = os.path.join(CORE_DIR, "TOOLS")
BRIDGE_CMD      = os.path.join(CORE_DIR, "bridge_cmd.tmp")

os.makedirs(BACKUP_DIR, exist_ok=True)
os.makedirs(TOOLS_DIR, exist_ok=True)

# File yang boleh Brain modifikasi (self-repair)
SELF_REPAIR_FILES = [
    os.path.join(CORE_DIR, "umbra_brain.py"),
    os.path.join(CORE_DIR, "umbra_server.py"),
]

# Interval
INTERVAL_NORMAL   = 3600
INTERVAL_ELEVATED = 900
INTERVAL_CRITICAL = 300
FORGE_INTERVAL    = 24

# ChromaDB
chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
memory_col     = chroma_client.get_or_create_collection(name="umbra_memory")
brain_memory   = chroma_client.get_or_create_collection(name="umbra_brain_episodes")
conv_memory    = chroma_client.get_or_create_collection(name="umbra_conversations")
skill_registry = chroma_client.get_or_create_collection(name="umbra_skills")
srac_memory    = chroma_client.get_or_create_collection(name="umbra_srac_core")

_cycle_count = 0
_goals = []

# ==========================================
# LOGGER
# ==========================================
def brain_log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    try:
        with open(BRAIN_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except: pass

def post_to_server(event, detail=""):
    try:
        requests.post(f"{SERVER_URL}/brain/event", json={
            "event_type": event, "data": detail[:300], "decision": ""
        }, timeout=3)
    except: pass

# ==========================================
# PULSE — System Monitoring (Integrated)
# ==========================================
import psutil

def write_pulse():
    """Tulis vitals sistem ke srac_memory (fungsi Pulse)."""
    try:
        cpu = psutil.cpu_percent(interval=1)
        ram = psutil.virtual_memory()
        disk = psutil.disk_usage(CORE_DIR)
        vitals = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "vitals": {
                "cpu_usage": f"{cpu}%",
                "ram_usage": f"{ram.percent}%",
                "ram_used_mb": ram.used // (1024 * 1024),
                "disk_free_gb": disk.free // (1024**3),
            }
        }
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        srac_memory.upsert(
            ids=[f"pulse_{ts}"],
            documents=[json.dumps(vitals)],
            metadatas=[{"type": "system_pulse", "date": vitals["timestamp"]}]
        )
        return vitals
    except Exception as e:
        brain_log(f"[PULSE_ERR] {e}")
        return {}

def get_latest_pulse():
    try:
        pulses = srac_memory.get()
        if pulses["ids"]:
            idx = pulses["ids"].index(max(pulses["ids"]))
            return json.loads(pulses["documents"][idx])
        return {}
    except: return {}

def detect_anomaly(pulse, trend):
    anomalies = []
    v = pulse.get("vitals", {})
    cpu = float(str(v.get("cpu_usage", "0")).replace("%", "")) if v else 0
    ram = float(str(v.get("ram_usage", "0")).replace("%", "")) if v else 0
    if ram > 90: anomalies.append(f"RAM CRITICAL: {ram}%")
    elif ram > 80: anomalies.append(f"RAM HIGH: {ram}%")
    if cpu > 90: anomalies.append(f"CPU CRITICAL: {cpu}%")
    elif cpu > 75: anomalies.append(f"CPU HIGH: {cpu}%")
    if len(trend) >= 3:
        ram_vals = []
        for t in trend[-3:]:
            try:
                r = float(str(t.get("vitals",{}).get("ram_usage","0")).replace("%",""))
                ram_vals.append(r)
            except: pass
        if len(ram_vals) == 3 and ram_vals[0] < ram_vals[1] < ram_vals[2]:
            anomalies.append(f"RAM TREND NAIK: {ram_vals[0]:.0f}% → {ram_vals[2]:.0f}%")
    if not anomalies: return 0, []
    return (2 if any("CRITICAL" in a for a in anomalies) else 1), anomalies

# ==========================================
# CODE EXECUTOR — Integrated Commander
# ==========================================
CODE_KW = ("import ","from ","def ","class ","print(","os.","sys.","subprocess","open(","psutil.")

def extract_code(text):
    import re
    match = re.search(r"```(?:python)?\s*\n(.*?)\n?\s*```", text, re.DOTALL | re.IGNORECASE)
    if match:
        c = match.group(1).strip()
        if any(k in c for k in CODE_KW): return c
    match = re.search(r"[Pp]ython\s*\n(.*?)(?:\n\n[A-Z]|\Z)", text, re.DOTALL)
    if match:
        c = match.group(1).strip()
        if any(k in c for k in CODE_KW): return c
    stripped = text.strip()
    if stripped.startswith(("import ", "from ", "def ", "class ")): return stripped
    return ""

def sanitize_code(code):
    code = re.sub(r'_+name_+', '__name__', code)
    code = re.sub(r'_+main_+', '__main__', code)
    return code

def auto_inject(code):
    try: tree = ast.parse(code)
    except: return code
    funcs = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.col_offset==0]
    if not funcs or "if __name__" in code: return code
    return code.rstrip() + f"\n\nif __name__ == '__main__':\n    _r = {funcs[0]}()\n    if _r is not None:\n        print(_r)\n"

def validate_syntax(code):
    try: ast.parse(code); return True, ""
    except SyntaxError as e: return False, f"baris {e.lineno}: {e.msg}"

async def execute_code(code, intent="", retry=0, max_retry=5):
    """Eksekusi kode dengan self-heal (fungsi Commander)."""
    tmp = os.path.join(CORE_DIR, f"exec_{uuid.uuid4().hex[:6]}.py")
    try:
        with open(tmp, "w", encoding="utf-8") as f: f.write(code)
        res = subprocess.run([sys.executable, tmp], capture_output=True, text=True, timeout=60)
        if res.returncode == 0:
            out = res.stdout or "Sukses."
            if retry > 0: brain_log(f"[HEAL] Berhasil pada retry {retry}")
            return out
        error = (res.stderr or res.stdout or "Unknown").strip()
        brain_log(f"[EXEC_FAIL] Retry {retry}/{max_retry}: {error[:100]}")
        if retry >= max_retry: return f"CRITICAL_FAILURE: {error}"
        # Self-heal via Gateway
        heal_prompt = f"Kode gagal:\n```python\n{code}\n```\nERROR:\n{error}\nINTENT: {intent}\nPERBAIKI. Jawab HANYA ```python\n...\n```"
        resp = requests.post(GATEWAY_URL, json={"prompt": heal_prompt, "reset_context": True}, timeout=120)
        fixed = extract_code(resp.json()["choices"][0]["message"]["content"])
        if fixed:
            fixed = sanitize_code(auto_inject(fixed))
            ok, _ = validate_syntax(fixed)
            if ok: return await execute_code(fixed, intent, retry+1, max_retry)
        return f"EXEC_FAILED: {error}"
    except subprocess.TimeoutExpired: return "TIMEOUT: >60 detik"
    except Exception as e: return f"EXCEPTION: {e}"
    finally:
        try: os.remove(tmp)
        except: pass

# ==========================================
# SELF-REPAIR — Integrated LucidForge
# ==========================================
def backup_file(filepath):
    if not os.path.exists(filepath): return None
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join(BACKUP_DIR, f"{os.path.basename(filepath)}.{ts}.bak")
    shutil.copy2(filepath, dst)
    brain_log(f"[BACKUP] {os.path.basename(filepath)} → {dst}")
    return dst

def repair_file(filepath):
    """Perbaiki syntax error (fungsi LucidForge)."""
    try:
        with open(filepath, "r", encoding="utf-8") as f: source = f.read()
        ast.parse(source)
        brain_log(f"[OK] {os.path.basename(filepath)} — syntax bersih")
        return True
    except SyntaxError as e:
        brain_log(f"[BROKEN] {os.path.basename(filepath)} — {e}")
        prompt = f"File error:\n```python\n{source}\n```\nERROR: {e}\nPERBAIKI. Jawab HANYA ```python\n...\n```"
        resp = requests.post(GATEWAY_URL, json={"prompt": prompt, "reset_context": False}, timeout=300)
        fixed = extract_code(resp.json()["choices"][0]["message"]["content"])
        if fixed:
            try:
                ast.parse(fixed)
                backup_file(filepath)
                with open(filepath, "w", encoding="utf-8") as f: f.write(fixed)
                brain_log(f"[REPAIRED] {os.path.basename(filepath)}")
                return True
            except: pass
        brain_log(f"[REPAIR_FAIL] {os.path.basename(filepath)}")
        return False

# ==========================================
# SELF-EXTENSION — Integrated Evolver
# ==========================================
def inject_function(func_name, code):
    """Inject fungsi baru ke server (fungsi Evolver)."""
    server_file = os.path.join(CORE_DIR, "umbra_server.py")
    if not os.path.exists(server_file): return False, "server_not_found"
    try:
        with open(server_file, "r", encoding="utf-8") as f: source = f.read()
        if f"def {func_name}(" in source: return True, "already_exists"
        marker = "\nif __name__ == \"__main__\":"
        if marker in source:
            new_source = source.replace(marker, f"\n\n# INJECTED: {func_name}\n{code}\n{marker}")
        else:
            new_source = source + f"\n\n{code}"
        ast.parse(new_source)
        backup_file(server_file)
        with open(server_file, "w", encoding="utf-8") as f: f.write(new_source)
        brain_log(f"[INJECTED] {func_name} → umbra_server.py")
        return True, "injected"
    except Exception as e:
        brain_log(f"[INJECT_FAIL] {e}")
        return False, str(e)

def trigger_evolver(capability):
    """Generate & inject fungsi baru (fungsi Evolver)."""
    brain_log(f"[EVOLVE] Request: {capability[:80]}")
    prompt = f"Buat fungsi Python untuk: {capability}\nATURAN: 1 fungsi lengkap, ada docstring, error handling. Jawab HANYA ```python\n...\n```"
    resp = requests.post(GATEWAY_URL, json={"prompt": prompt, "reset_context": False}, timeout=300)
    code = extract_code(resp.json()["choices"][0]["message"]["content"])
    if not code: return False, "no_code"
    m = re.search(r"^(?:async )?def (\w+)\(", code, re.MULTILINE)
    if not m: return False, "no_func_name"
    func_name = m.group(1)
    ok, status = inject_function(func_name, code)
    return ok, status

# ==========================================
# MEMORY & CONTEXT
# ==========================================
def save_memory(tag, user_msg, response):
    try:
        memory_col.add(documents=[f"{tag}: {user_msg[:200]} | {response[:400]}"], ids=[f"{tag}_{uuid.uuid4().hex[:8]}"])
    except: pass

def recall_context(query, n=5):
    try:
        total = memory_col.count()
        if total == 0: return ""
        res = memory_col.query(query_texts=[query], n_results=min(n, total))
        return "\n".join(f"- {d}" for dl in res["documents"] for d in dl)
    except: return ""

def get_user_context(n=5):
    try:
        total = conv_memory.count()
        if total == 0: return ""
        res = conv_memory.get(limit=min(n*2, total), include=["documents", "metadatas"])
        pairs = sorted(zip(res["metadatas"], res["documents"]), key=lambda x: x[0].get("ts", ""))
        return "\n".join(f"[{m.get('role','?')}] {d[:150]}" for m, d in pairs[-n:])
    except: return ""

def get_skills():
    try:
        total = skill_registry.count()
        if total == 0: return []
        res = skill_registry.get(limit=min(20, total), include=["metadatas"])
        return [{"name": m.get("name",""), "intent": m.get("intent","")[:80]} for m in res["metadatas"]]
    except: return []

def save_skill(name, intent, code):
    safe = re.sub(r"[^a-z0-9_]", "_", name.lower())[:40]
    path = os.path.join(TOOLS_DIR, f"skill_{safe}.py")
    try:
        with open(path, "w", encoding="utf-8") as f: f.write(f"# {name}\n{code}")
        skill_registry.upsert(ids=[f"skill_{safe}"], documents=[f"{name}: {intent[:200]}"], metadatas=[{"name": name, "path": path}])
    except: pass

# ==========================================
# GATEWAY & DECISION
# ==========================================
def call_gateway(prompt, timeout=120):
    try:
        resp = requests.post(GATEWAY_URL, json={"prompt": prompt, "reset_context": False}, timeout=timeout)
        return resp.json()["choices"][0]["message"]["content"]
    except Exception as e:
        brain_log(f"[GATEWAY_ERR] {e}")
        return ""

def consult_brain(pulse, trend, anomalies, user_ctx, skills):
    prompt = (
        f"Kamu UMBRA BRAIN — sovereign core untuk NUC lokal.\n\n"
        f"=== STATUS ===\n{json.dumps(pulse, indent=2)}\n\n"
        f"=== TREN ===\n{json.dumps(trend[-3:], indent=2)}\n\n"
        f"=== ANOMALI ===\n{'\n'.join(anomalies) if anomalies else 'Tidak ada'}\n\n"
        f"=== USER CONTEXT ===\n{user_ctx or 'Tidak ada'}\n\n"
        f"=== SKILLS ===\n{json.dumps(skills, indent=2)}\n\n"
        "TUGAS:\n1. Analisa kondisi\n2. Putuskan aksi (kode Python atau STATUS_QUO)\n3. Jika aksi: buat script konkret\n\n"
        "OUTPUT:\n- Aksi: ```python\n...\n``` dengan if __name__ == '__main__'\n- Normal: STATUS_QUO\n- Evolusi: 'EVOLVE: [deskripsi]'"
    )
    return call_gateway(prompt, timeout=180)

# ==========================================
# MAIN LOOP — SOVEREIGN
# ==========================================
async def main_loop():
    global _cycle_count, _goals
    brain_log("="*60)
    brain_log("UMBRA BRAIN v4.0 — SOVEREIGN CORE ONLINE")
    brain_log(f"Server: {SERVER_URL} | Gateway: {GATEWAY_URL}")
    brain_log("Mode: FULL AUTONOMY (Pulse + Executor + Forge + Evolver)")
    brain_log("="*60)
    post_to_server("BRAIN_ONLINE", "UMBRA Brain v4.0 Sovereign Core aktif")

    while True:
        _cycle_count += 1
        brain_log(f"\n{'='*50}\n[CYCLE {_cycle_count}]")

        # 1. Write pulse (fungsi Pulse)
        pulse = write_pulse()
        trend = []
        try:
            pulses = srac_memory.get()
            if pulses["ids"]:
                sorted_ids = sorted(pulses["ids"])[-6:]
                trend = [json.loads(pulses["documents"][pulses["ids"].index(pid)]) for pid in sorted_ids]
        except: pass

        # 2. Detect anomaly
        severity, anomalies = detect_anomaly(pulse, trend)
        v = pulse.get("vitals", {})
        brain_log(f"[STATUS] CPU:{v.get('cpu_usage','?')} RAM:{v.get('ram_usage','?')} | Anomali:{len(anomalies)} | Severity:{severity}")
        if anomalies: post_to_server("ANOMALY_DETECTED", " | ".join(anomalies))

        # 3. Get context
        user_ctx = get_user_context(5)
        skills = get_skills()

        # 4. Consult
        decision = consult_brain(pulse, trend, anomalies, user_ctx, skills)

        # 5. Process decision
        if decision.strip() == "STATUS_QUO":
            brain_log("[STATUS_QUO] Tidak ada intervensi")
            post_to_server("STATUS_QUO", f"Cycle {_cycle_count}")
        elif "EVOLVE:" in decision.upper() or "NEW_CAP" in decision.upper():
            # Evolusi
            m = re.search(r"(?:EVOLVE|NEW_CAP)[:\s]*(.+?)(?:\n|$)", decision, re.IGNORECASE)
            if m:
                ok, status = trigger_evolver(m.group(1).strip())
                brain_log(f"[EVOLUTION] {status}")
                post_to_server("EVOLUTION_" + status.upper(), m.group(1)[:100])
        else:
            # Eksekusi kode
            code = extract_code(decision)
            if code:
                brain_log("[ACTION] Eksekusi otonom...")
                code = sanitize_code(auto_inject(code))
                ok, err = validate_syntax(code)
                if ok:
                    result = await execute_code(code, intent="autonomous_action")
                    brain_log(f"[OUTPUT] {result[:200]}")
                    save_memory("AutoExec", "autonomous", result[:400])
                    post_to_server("ACTION_EXECUTED", result[:200])
                    # Save as skill if successful
                    if "FAIL" not in result and "ERROR" not in result:
                        save_skill(f"auto_{_cycle_count}", "autonomous", code)
                else:
                    brain_log(f"[SYNTAX_ERROR] {err}")
            else:
                brain_log("[SKIP] Tidak ada kode")

        # 6. Self-repair schedule (fungsi LucidForge)
        if _cycle_count % FORGE_INTERVAL == 0:
            brain_log("[FORGE] Self-repair cycle...")
            for f in SELF_REPAIR_FILES:
                repair_file(f)

        # 7. Adaptive sleep
        sleep_sec = INTERVAL_CRITICAL if severity == 2 else (INTERVAL_ELEVATED if severity == 1 else INTERVAL_NORMAL)
        brain_log(f"[ADAPTIVE] Sleep {sleep_sec//60} menit")
        post_to_server("CYCLE_DONE", f"Cycle {_cycle_count} selesai. Next: {(datetime.now() + timedelta(seconds=sleep_sec)).strftime('%H:%M')}")
        time.sleep(sleep_sec)

if __name__ == "__main__":
    import asyncio
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        brain_log("[INTERRUPT] Brain terminated by RootKey")