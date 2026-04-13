"""
UMBRA HEARTBEAT — Silent Background Monitor
Ganti Pulse yang berisik dengan heartbeat yang silent.
Jalankan sebagai script terpisah (background) atau
import sebagai modul di Brain/Server.
"""
import os, platform, psutil, datetime, time, json, requests, socket
import chromadb
import threading

CORE_DIR   = r"C:\UMBRA_CORE"
SERVER_URL = "http://localhost:8000"
INTERVAL   = 300  # 5 menit — lebih jarang, lebih ringan

chroma_client = chromadb.PersistentClient(path=os.path.join(CORE_DIR, "chroma_db"))
srac_memory   = chroma_client.get_or_create_collection(name="umbra_srac_core")

def collect() -> dict:
    """Kumpulkan data sistem secara silent."""
    mem  = psutil.virtual_memory()
    disk = psutil.disk_usage("C:")
    return {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "vitals": {
            "cpu_usage":    f"{psutil.cpu_percent(interval=1)}%",
            "ram_usage":    f"{mem.percent}%",
            "ram_free_mb":  mem.available // (1024**2),
            "disk_free":    f"{disk.free // (2**30)} GB",
            "disk_percent": f"{disk.percent}%",
            "os":           platform.system(),
            "release":      platform.release(),
        },
        "tools_count": len([f for f in os.listdir(os.path.join(CORE_DIR, "TOOLS"))
                            if f.endswith(".py")] if os.path.exists(
                            os.path.join(CORE_DIR, "TOOLS")) else []),
        "status": "OPERATIONAL",
    }

def beat():
    """Satu detak — simpan ke ChromaDB dan POST ke Server. Silent."""
    data = collect()
    ts   = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    try:
        srac_memory.upsert(
            ids=[f"hb_{ts}"],
            documents=[json.dumps(data)],
            metadatas=[{"type": "heartbeat", "date": data["timestamp"]}]
        )
    except: pass
    try:
        requests.post(f"{SERVER_URL}/pulse", json={"data": data}, timeout=3)
    except: pass

def run_forever():
    """Loop heartbeat — jalan di background thread."""
    while True:
        try:
            beat()
        except: pass
        time.sleep(INTERVAL)

def start_background():
    """Mulai heartbeat sebagai daemon thread — tidak ganggu program utama."""
    t = threading.Thread(target=run_forever, daemon=True)
    t.start()
    return t

if __name__ == "__main__":
    print("[HEARTBEAT] Mulai silent monitoring...")
    print(f"[HEARTBEAT] Interval: {INTERVAL}s | Server: {SERVER_URL}")
    print("[HEARTBEAT] Tidak ada output lagi setelah ini — berjalan di background")
    run_forever()