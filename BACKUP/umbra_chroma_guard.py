"""
UMBRA CHROMA GUARD — Auto-Recovery ChromaDB
Jalankan SEBELUM brain atau server.
Atau import fungsinya di awal brain/server.
"""
import os, shutil, json, chromadb
from datetime import datetime

CORE_DIR   = r"C:\UMBRA_CORE"
CHROMA_PATH = os.path.join(CORE_DIR, "chroma_db")
BACKUP_PATH = os.path.join(CORE_DIR, "chroma_db_backup")

COLLECTIONS = [
    "umbra_memory",
    "umbra_brain_episodes",
    "umbra_srac_core",
    "umbra_skills",
    "umbra_conversations",
    "umbra_meta_heuristics",
]

def log(msg):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [CHROMA_GUARD] {msg}", flush=True)

def test_chroma() -> bool:
    """Test apakah ChromaDB bisa dibuka dan diquery."""
    try:
        c = chromadb.PersistentClient(path=CHROMA_PATH)
        # Test semua collection
        for name in COLLECTIONS:
            col = c.get_or_create_collection(name=name)
            col.count()  # ini yang sering crash kalau corrupt
        log("ChromaDB OK")
        return True
    except Exception as e:
        log(f"ChromaDB ERROR: {e}")
        return False

def backup_chroma():
    """Backup ChromaDB sebelum reset."""
    if not os.path.exists(CHROMA_PATH):
        return
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dst = os.path.join(CORE_DIR, f"chroma_db_bak_{ts}")
    try:
        shutil.copytree(CHROMA_PATH, dst)
        log(f"Backup saved: {dst}")
    except Exception as e:
        log(f"Backup gagal: {e}")

def reset_chroma():
    """Hapus ChromaDB yang corrupt dan buat ulang."""
    log("Mereset ChromaDB...")
    backup_chroma()
    try:
        if os.path.exists(CHROMA_PATH):
            shutil.rmtree(CHROMA_PATH)
        os.makedirs(CHROMA_PATH, exist_ok=True)
        # Buat ulang semua collection
        c = chromadb.PersistentClient(path=CHROMA_PATH)
        for name in COLLECTIONS:
            if "memory" in name:
                c.get_or_create_collection(name=name, metadata={"hnsw:space": "cosine"})
            else:
                c.get_or_create_collection(name=name)
        log("ChromaDB berhasil direset dan dibuat ulang")
        return True
    except Exception as e:
        log(f"Reset gagal: {e}")
        return False

def get_safe_client():
    """
    Return ChromaDB client yang sudah dipastikan sehat.
    Kalau corrupt, auto-reset dulu.
    Panggil ini di awal brain dan server sebagai pengganti chromadb.PersistentClient langsung.
    """
    if not test_chroma():
        log("ChromaDB corrupt — auto-recovery...")
        if reset_chroma():
            log("Recovery berhasil")
        else:
            log("Recovery gagal — coba manual")
            raise RuntimeError("ChromaDB tidak bisa diperbaiki")
    return chromadb.PersistentClient(path=CHROMA_PATH)

if __name__ == "__main__":
    print("=" * 50)
    print(" UMBRA CHROMA GUARD — Health Check & Recovery")
    print("=" * 50)

    if test_chroma():
        print("STATUS: ChromaDB sehat, tidak perlu recovery")
    else:
        print("STATUS: ChromaDB corrupt, memulai recovery...")
        ok = reset_chroma()
        if ok:
            print("RESULT: Recovery berhasil — bisa jalankan Brain dan Server")
        else:
            print("RESULT: Recovery gagal — coba hapus manual folder chroma_db")
