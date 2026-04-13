"""
UMBRA PULSE v1.0 — SRAC Environmental Awareness & Persistent Memory
Fungsi: Audit Hardware, Mapping Tools, dan Sinkronisasi ChromaDB.
"""

import os, platform, psutil, datetime, time, json
import chromadb

# ==========================================
# KONFIGURASI
# ==========================================
CORE_DIR = r"C:\UMBRA_CORE"
TOOLS_DIR = os.path.join(CORE_DIR, "TOOLS")
os.makedirs(TOOLS_DIR, exist_ok=True)

# Inisialisasi Memori ChromaDB
chroma_client = chromadb.PersistentClient(path=os.path.join(CORE_DIR, "chroma_db"))
srac_memory = chroma_client.get_or_create_collection(name="umbra_srac_core")

def get_system_vitals():
    """Mengambil status kesehatan NUC."""
    vitals = {
        "os": platform.system(),
        "release": platform.release(),
        "cpu_usage": f"{psutil.cpu_percent()}%",
        "ram_usage": f"{psutil.virtual_memory().percent}%",
        "disk_free": f"{psutil.disk_usage('C:').free // (2**30)} GB"
    }
    return vitals

def map_available_tools():
    """Mendata semua senjata (skrip) di folder TOOLS."""
    tools = [f for f in os.listdir(TOOLS_DIR) if f.endswith('.py')]
    return tools

def pulse_check():
    """Siklus kesadaran SRAC."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    vitals = get_system_vitals()
    tools = map_available_tools()
    
    # Metadata Kesadaran
    awareness_data = {
        "timestamp": timestamp,
        "vitals": vitals,
        "tools_count": len(tools),
        "tools_list": tools,
        "status": "OPERATIONAL"
    }

    # Simpan ke Persistent Memory (ChromaDB)
    # Gunakan ID berdasarkan tanggal agar bisa ditarik sejarahnya (Learning)
    srac_memory.upsert(
        ids=[f"pulse_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"],
        documents=[json.dumps(awareness_data)],
        metadatas=[{"type": "system_pulse", "date": timestamp}]
    )
    
    return awareness_data

if __name__ == "__main__":
    print("=" * 50)
    print(" UMBRA PULSE — SRAC AWARENESS ACTIVE")
    print(f" Target Path: {CORE_DIR}")
    print("=" * 50)
    
    while True:
        try:
            data = pulse_check()
            print(f"[{data['timestamp']}] SRAC: Environment Mapped. Tools: {data['tools_count']} detected.")
            
            # Pulse setiap 30 menit untuk menjaga memori tetap segar
            time.sleep(1800) 
        except KeyboardInterrupt:
            print("[*] SRAC Pulse Terminated.")
            break
        except Exception as e:
            print(f"[!] SRAC_ERR: {e}")
            time.sleep(10)