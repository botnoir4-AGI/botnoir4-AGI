import os, uuid, asyncio, requests, re
from datetime import datetime
import chromadb

# ==========================================
# KONFIGURASI ADAPTIF
# ==========================================
GATEWAY_URL  = "http://localhost:8001/v1/chat/completions"
CHROMA_PATH  = r"C:\UMBRA_CORE\chroma_db"
CORE_DIR     = r"C:\UMBRA_CORE"
TOP_K_MEMORY = 5 # Ambil 5 memori terdekat

os.makedirs(CORE_DIR, exist_ok=True)
os.makedirs(CHROMA_PATH, exist_ok=True)

chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)
memory_col = chroma_client.get_or_create_collection(
    name="umbra_memory",
    metadata={"hnsw:space": "cosine"}
)

def save_to_memory(role: str, text: str):
    doc_id = f"cli_{uuid.uuid4().hex[:8]}"
    meta = {"role": role, "timestamp": datetime.now().isoformat()}
    memory_col.add(documents=[text], metadatas=[meta], ids=[doc_id])

async def ask_gateway(prompt_text):
    payload = {
        "prompt": prompt_text,
        "agent_name": "UMBRA_BRAIN_CLI",
        "reset_context": True
    }
    try:
        response = await asyncio.to_thread(
            requests.post, GATEWAY_URL, json=payload, timeout=300
        )
        if response.status_code == 200:
            return response.json()['choices'][0]['message']['content']
        return f"[!] Error Gateway: {response.status_code}"
    except Exception as e:
        return f"[!] Gagal terhubung ke Port 8001: {e}"

async def main_loop():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*60)
    print(" 🛡️ UMBRA BRAIN CLI v1.1 — RAG ENFORCED")
    print(f" Status Memory : {memory_col.count()} entries")
    print("="*60)

    while True:
        user_input = input("\n[ARCHITECT]> ").strip()
        if user_input.lower() in ['exit', 'quit']: break
        if not user_input: continue

        # 1. RETRIEVE MEMORY (RAG)
        context_str = ""
        try:
            results = memory_col.query(query_texts=[user_input], n_results=TOP_K_MEMORY)
            if results and results['documents'] and results['documents'][0]:
                # Gabungkan hasil memori menjadi satu string
                context_str = "\n".join([f"- {doc}" for doc in results['documents'][0]])
        except: pass

        # 2. INJEKSI SISTEM (Memaksa Persona Umbra)
        system_instruction = (
            "Kamu adalah Umbra, agen AI berdaulat yang beroperasi di mesin NUC Arsitek (Adiguna Sopyan).\n"
            "Gunakan data memori berikut untuk menjawab jika relevan.\n"
            f"[DATA_MEMORI_LOKAL]:\n{context_str}\n\n"
            "Gunakan bahasa santai dan teknis. Jangan perkenalkan diri sebagai Gemini biasa."
        )

        final_prompt = f"{system_instruction}\n\n[USER]: {user_input}"
        
        print("[*] Menghubungkan ke Saraf Pusat...")
        reply = await ask_gateway(final_prompt)
        
        print(f"\n[UMBRA]:\n{reply}")
        
        # 3. Simpan interaksi ke Memori agar RAG makin pintar
        save_to_memory("user", user_input)
        save_to_memory("assistant", reply)

if __name__ == "__main__":
    asyncio.run(main_loop())