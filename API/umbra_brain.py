"""
UMBRA BRAIN v2.0 — Proactive Orchestration Core + LucidForge Integration
Fungsi: Analisa kondisi, injeksi keputusan, dan rawat diri sendiri.
"""

import os, json, time, requests, chromadb, sys
from datetime import datetime

# ==========================================
# KONFIGURASI
# ==========================================
CORE_DIR        = r"C:\UMBRA_CORE"
BRIDGE_CMD      = os.path.join(CORE_DIR, "bridge_cmd.tmp")
GATEWAY_URL     = "http://localhost:8001/v1/chat/completions"
LUCIDFORGE_PATH = os.path.join(CORE_DIR, "umbra_lucidforge.py")
BRAIN_LOG       = os.path.join(CORE_DIR, "brain.log")

chroma_client = chromadb.PersistentClient(path=os.path.join(CORE_DIR, "chroma_db"))
srac_memory   = chroma_client.get_or_create_collection(name="umbra_srac_core")
brain_memory  = chroma_client.get_or_create_collection(name="umbra_brain_episodes")

# Berapa siklus sekali Brain panggil LucidForge
FORGE_INTERVAL_CYCLES = 24  # ~24 jam kalau interval 1 jam
_cycle_count = 0


# ==========================================
# LOGGER
# ==========================================
def brain_log(msg):
    ts   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    with open(BRAIN_LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


# ==========================================
# EPISODIC MEMORY — Brain ingat polanya
# ==========================================
def save_episode(event_type, data, decision):
    """Simpan episode ke memori Brain agar bisa belajar dari pola."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    doc = json.dumps({
        "timestamp": ts,
        "event":     event_type,
        "data":      data,
        "decision":  decision,
    })
    brain_memory.upsert(
        ids=[f"ep_{datetime.now().strftime('%Y%m%d_%H%M%S')}"],
        documents=[doc],
        metadatas=[{"type": event_type, "date": ts}]
    )


def recall_patterns(query, n=5):
    """Ambil episode relevan dari memori untuk konteks keputusan."""
    try:
        total = brain_memory.count()
        if total == 0:
            return "Belum ada episode tersimpan."
        results = brain_memory.query(
            query_texts=[query],
            n_results=min(n, total),
        )
        docs = results["documents"][0] if results["documents"] else []
        return "\n".join([f"- {d}" for d in docs])
    except:
        return ""


# ==========================================
# PULSE READER — ambil kondisi terbaru + tren
# ==========================================
def get_latest_awareness():
    """Ambil kondisi fisik terbaru dari Pulse."""
    try:
        pulses = srac_memory.get()
        if pulses["ids"]:
            latest_idx = pulses["ids"].index(max(pulses["ids"]))
            return pulses["documents"][latest_idx]
        return json.dumps({"status": "Pulse Offline"})
    except:
        return json.dumps({"status": "Pulse Error"})


def get_pulse_trend(n=5):
    """Ambil n pulse terakhir untuk analisa tren."""
    try:
        pulses = srac_memory.get()
        if not pulses["ids"]:
            return []
        sorted_ids = sorted(pulses["ids"])[-n:]
        docs       = []
        for pid in sorted_ids:
            idx = pulses["ids"].index(pid)
            docs.append(pulses["documents"][idx])
        return docs
    except:
        return []


# ==========================================
# GATEWAY CALL
# ==========================================
def call_gateway(prompt):
    try:
        res = requests.post(
            GATEWAY_URL,
            json={"prompt": prompt, "reset_context": False},
            timeout=60,
        )
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        brain_log(f"[GATEWAY_ERR] {e}")
        return "STATUS_QUO"


# ==========================================
# ANALISA PROAKTIF — dengan konteks tren + memori
# ==========================================
def consult_brain(status, trend, patterns):
    prompt = (
        "Kamu adalah UMBRA BRAIN — core analitik sistem UMBRA.\n\n"
        f"KONDISI TERKINI:\n{status}\n\n"
        f"TREN 5 PULSE TERAKHIR:\n{trend}\n\n"
        f"POLA YANG PERNAH TERJADI:\n{patterns}\n\n"
        "TUGAS:\n"
        "1. Analisa kondisi dan tren secara dingin.\n"
        "2. Kalau ada masalah atau optimasi yang bisa dilakukan, buat script Python.\n"
        "3. Kalau semua normal, balas hanya: STATUS_QUO\n\n"
        "FORMAT: Hanya blok ```python\\n...\\n``` jika ada aksi, atau kata STATUS_QUO."
    )
    return call_gateway(prompt)


# ==========================================
# INJECT KE COMMANDER
# ==========================================
def inject_command(brain_output, intent="AUTONOMOUS_DIAGNOSTIC_ACTION"):
    if "```python" in brain_output or "```Python" in brain_output:
        payload = {
            "sender": "UMBRA_BRAIN_POC",
            "body":   intent,
            "code":   brain_output,
        }
        with open(BRIDGE_CMD, "w", encoding="utf-8") as f:
            json.dump(payload, f)
        return True
    return False


# ==========================================
# LUCIDFORGE TRIGGER — Brain rawat dirinya sendiri
# ==========================================
def trigger_lucidforge():
    """Brain memanggil LucidForge untuk memperbaiki dan memperkuat semua modul."""
    if not os.path.exists(LUCIDFORGE_PATH):
        brain_log("[FORGE] umbra_lucidforge.py tidak ditemukan, skip.")
        return

    brain_log("[FORGE] Memanggil LucidForge untuk self-maintenance...")
    payload = {
        "sender": "UMBRA_BRAIN_POC",
        "body":   "AUTONOMOUS_EXECUTION",
        "code":   f"```python\nimport subprocess, sys\nsubprocess.run([sys.executable, r'{LUCIDFORGE_PATH}', 'full'], check=False)\nprint('[FORGE] LucidForge cycle selesai.')\n```",
    }
    with open(BRIDGE_CMD, "w", encoding="utf-8") as f:
        json.dump(payload, f)
    brain_log("[FORGE] LucidForge job dikirim ke Commander.")


# ==========================================
# MAIN LOOP
# ==========================================
if __name__ == "__main__":
    print("=" * 55)
    print(" UMBRA BRAIN v2.0 — PROACTIVE ORCHESTRATION ACTIVE")
    print(" Episodic Memory: ON | LucidForge: ON")
    print("=" * 55)

    while True:
        _cycle_count += 1
        now    = datetime.now().strftime("%H:%M:%S")
        status = get_latest_awareness()

        # Ambil tren dan pola
        trend_raw = get_pulse_trend(5)
        trend_str = "\n".join(trend_raw) if trend_raw else "Belum ada data tren."
        patterns  = recall_patterns(status)

        brain_log(f"[CYCLE {_cycle_count}] Menganalisa kondisi sistem...")

        decision = consult_brain(status, trend_str, patterns)

        if decision.strip() != "STATUS_QUO":
            injected = inject_command(decision)
            if injected:
                brain_log(f"[ACTION_INJECTED] Keputusan otonom dikirim ke Commander.")
                save_episode("ACTION", status, decision[:200])
        else:
            brain_log(f"[STATUS_QUO] Tidak ada intervensi diperlukan.")
            save_episode("STATUS_QUO", status, "No action needed.")

        # Setiap FORGE_INTERVAL_CYCLES, Brain panggil LucidForge
        if _cycle_count % FORGE_INTERVAL_CYCLES == 0:
            brain_log(f"[FORGE_SCHEDULE] Saatnya self-maintenance...")
            trigger_lucidforge()

        # Brain berdetak setiap 1 jam
        time.sleep(3600)