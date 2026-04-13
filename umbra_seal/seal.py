import ollama
import os
import chromadb

# Direktori lo
BASE_DIR = r"C:\UMBRA_CORE\umbra_seal"
BRAIN_FEED = os.path.join(BASE_DIR, "Feed")
DB_PATH = os.path.join(BASE_DIR, "seal_db")

# Inisialisasi Database (Otak Permanen)
client = chromadb.PersistentClient(path=DB_PATH)
collection = client.get_or_create_collection(name="seal_knowledge")

def sync_brain():
    if not os.path.exists(BRAIN_FEED):
        os.makedirs(BRAIN_FEED)
        print("Folder Feed siap. Masukin file .txt di sana.")
        return

    files = [f for f in os.listdir(BRAIN_FEED) if f.endswith('.txt')]
    
    for file in files:
        path = os.path.join(BRAIN_FEED, file)
        with open(path, 'r', encoding='utf-8') as f:
            text = f.read()
            
        # SEAL: Proses Embedding pake Nomic yang udah ada di NUC lo
        print(f"SEAL sedang menyerap: {file}...")
        
        # Simpan ke database vektor
        collection.add(
            documents=[text],
            ids=[file]
        )
        print(f"Berhasil! {file} sekarang jadi bagian dari pengetahuan Qwen.")

if __name__ == "__main__":
    sync_brain()