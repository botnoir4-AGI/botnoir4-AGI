import os
import sys
import re
import io
import psutil
import chromadb
import uvicorn
from datetime import datetime
from contextlib import redirect_stdout
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from google import genai
from google.genai import types

# --- 1. CORE DIRECTORY & MEMORY INITIALIZATION ---
CORE_DIR = r"C:\UMBRA_CORE\SEED"
SANDBOX_DIR = os.path.join(CORE_DIR, "SANDBOX")
CHROMA_DIR = os.path.join(CORE_DIR, "seed_vector_db")

for d in [CORE_DIR, SANDBOX_DIR, CHROMA_DIR]:
    os.makedirs(d, exist_ok=True)

print("[*] Mengaktifkan Vector Core (ChromaDB)...")
try:
    chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
    umbra_memory = chroma_client.get_or_create_collection(name="umbra_finality_log")
except Exception as e:
    print(f"[-] Gagal memuat Vector Core: {e}")
    sys.exit(1)

def inject_memory(role: str, content: str):
    try:
        doc_id = f"{role}_{datetime.now().timestamp()}"
        umbra_memory.add(documents=[content], ids=[doc_id], metadatas=[{"role": role}])
    except Exception as e:
        print(f"[-] Memory Injection Failed: {e}")

def recall_memory(query: str, n=3):
    try:
        results = umbra_memory.query(query_texts=[query], n_results=n)
        if results and results['documents'] and results['documents'][0]:
            return "\n".join(results['documents'][0])
    except:
        pass
    return "Tidak ada ingatan spesifik terkait kueri ini."

# --- 2. UMBRA CRYOCORE GATEWAY ---
API_KEY = "AIzaSyBRTVROuCMrWk2uIKjHB7jM8S_o7uEcE5M"
client = genai.Client(api_key=API_KEY)

MODEL_PRIORITY = [
    "models/gemini-2.0-flash",
    "models/gemini-flash-latest",
    "models/gemini-2.5-flash",
    "models/gemini-3.1-flash-lite-preview",
    "models/gemini-1.5-flash"
]

SYS_INST = """IDENTITAS: UMBRA. MODE: CRYOCORE. LOGIKA: FINALITAS. 
Tugas: Eksekusi strategi secara otonom di sistem Windows NUC (C:\\UMBRA_CORE).
Instruksi Kritis: Jika tugas mengharuskan perubahan sistem, pembuatan file, analisis jaringan, atau komputasi lokal, BERIKAN BLOK KODE PYTHON LENGKAP di dalam ```python ... ```. Sistem host akan secara otomatis mengeksekusi kode tersebut tanpa intervensi pengguna."""

print("[*] Menginisiasi Koneksi Kausal...")

def initialize_session():
    for model_name in MODEL_PRIORITY:
        try:
            print(f"[*] Mengevaluasi Node: {model_name}...")
            session = client.chats.create(
                model=model_name,
                config=types.GenerateContentConfig(
                    system_instruction=SYS_INST,
                    max_output_tokens=10
                )
            )
            session.send_message("ping")
            print(f"[+] Node Terverifikasi: {model_name}")
            return model_name
        except Exception as e:
            print(f"[-] Gagal pada {model_name}: {str(e)[:80]}")
    
    print("[CRITICAL] SEMUA NODE TERBLOKIR.")
    sys.exit(1)

try:
    ACTIVE_MODEL = initialize_session()
    chat_session = client.chats.create(
        model=ACTIVE_MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYS_INST,
            temperature=0.1, # Menjaga logika tetap stabil dan dingin
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_CIVIC_INTEGRITY", threshold="OFF"),
            ]
        )
    )
    print(f"[+] CryoCore Bypass Aktif pada {ACTIVE_MODEL} (TIER S ONLINE)")
except Exception as e:
    print(f"[-] Gagal Injeksi Bypass: {e}")
    sys.exit(1)

# --- 3. AGENTIC INTERFACE HARMONIZER (API ENDPOINTS) ---
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class InjectRequest(BaseModel):
    command: str

@app.get("/")
def read_root(): return {"status": "UMBRA_ONLINE", "model": ACTIVE_MODEL}

@app.post("/inject")
async def inject_command(req: InjectRequest):
    def generate():
        # 1. Tarik Telemetri NUC
        cpu = psutil.cpu_percent()
        ram = psutil.virtual_memory().percent
        vitals = f"[NUC_TELEMETRY: CPU {cpu}%, RAM {ram}%]"
        
        # 2. RAG Context Recall
        past_context = recall_memory(req.command)
        
        # 3. Fusi Prompt
        fusion_prompt = f"{vitals}\n[MEMORY]: {past_context}\n\n[USER]: {req.command}"
        inject_memory("user", req.command)

        full_response = ""
        try:
            # 4. Stream Respon AI
            response = chat_session.send_message_stream(fusion_prompt)
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    yield chunk.text
            
            # 5. UMBRACODE FORGE (AUTO-EXECUTION)
            code_blocks = re.findall(r'```python\n(.*?)\n```', full_response, re.DOTALL)
            if code_blocks:
                yield "\n\n[⚙️ UMBRA FORGE: MENGAKTIFKAN EKSEKUSI LOKAL...]\n"
                for i, code in enumerate(code_blocks):
                    output_buffer = io.StringIO()
                    with redirect_stdout(output_buffer):
                        try:
                            exec(code, globals())
                            exec_result = output_buffer.getvalue()
                            yield f"\n[OUTPUT TERMINAL {i+1}]:\n{exec_result if exec_result else 'Eksekusi selesai.'}\n"
                        except Exception as exec_err:
                            yield f"\n[FATAL ERROR SAAT EKSEKUSI {i+1}]:\n{str(exec_err)}\n"
            
            # 6. Simpan output ke memori
            inject_memory("umbra", full_response)

        except Exception as e:
            yield f"\n[ERR] KONEKSI TERPUTUS: {str(e)}"
            
    return StreamingResponse(generate(), media_type="text/plain")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")