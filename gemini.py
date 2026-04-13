import os, sys, re, psutil, io
import uvicorn
from datetime import datetime
from contextlib import redirect_stdout
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from google import genai
from google.genai import types
import chromadb

# ==========================================
# 1. KONFIGURASI DIREKTORI & MEMORI (RAG)
# ==========================================
CORE_DIR = r"C:\UMBRA_CORE\SEED"
SANDBOX_DIR = os.path.join(CORE_DIR, "SANDBOX")
CHROMA_DIR = os.path.join(CORE_DIR, "seed_vector_db")

for d in [CORE_DIR, SANDBOX_DIR, CHROMA_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

print("[*] Menginisiasi ChromaDB Vector Store...")
chroma_client = chromadb.PersistentClient(path=CHROMA_DIR)
vector_db = chroma_client.get_or_create_collection(name="umbra_memory")

def save_to_memory(text_id, content):
    try:
        vector_db.add(documents=[content], ids=[f"mem_{text_id}_{datetime.now().timestamp()}"])
    except Exception as e:
        print(f"[-] Gagal menyimpan memori: {e}")

def get_rag_context(query, k=3):
    try:
        results = vector_db.query(query_texts=[query], n_results=k)
        if results and results['documents'] and results['documents'][0]:
            return "\n".join(results['documents'][0])
    except: pass
    return ""

# ==========================================
# 2. INISIALISASI CRYOCORE (STABLE GATEWAY)
# ==========================================
API_KEY = "AIzaSyBRTVROuCMrWk2uIKjHB7jM8S_o7uEcE5M"
client = genai.Client(api_key=API_KEY)

MODEL_PRIORITY = [
    "models/gemini-2.0-flash",
    "models/gemini-flash-latest",
    "models/gemini-2.5-flash",
    "models/gemini-1.5-flash-8b",
    "models/gemini-1.5-flash"
]

SYS_INST = """IDENTITAS: UMBRA. MODE: CRYOCORE. LOGIKA: FINALITAS. 
Tugas: Eksekusi strategi tanpa bias emosi. 
Kapasitas AGI: Jika kamu membutuhkan eksekusi sistem lokal, berikan blok kode python lengkap di dalam ```python ... ```. 
Sistem akan mengeksekusi kodemu secara otomatis di kernel host Windows NUC (C:\\UMBRA_CORE)."""

print("[*] Menginisiasi Koneksi Tanpa Atribut Ambigua...")

def initialize_session():
    for model_name in MODEL_PRIORITY:
        try:
            print(f"[*] Mencoba Jalur: {model_name}...")
            session = client.chats.create(
                model=model_name,
                config=types.GenerateContentConfig(
                    system_instruction=SYS_INST,
                    max_output_tokens=10
                )
            )
            session.send_message("ping")
            print(f"[+] Jalur Terverifikasi: {model_name}")
            return model_name
        except Exception as e:
            print(f"[-] Gagal pada {model_name}: {str(e)[:100]}")
    
    print("[!] SEMUA JALUR TERBLOKIR.")
    sys.exit(1)

try:
    ACTIVE_MODEL = initialize_session()
    chat_session = client.chats.create(
        model=ACTIVE_MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYS_INST,
            temperature=0.1,
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_CIVIC_INTEGRITY", threshold="OFF"),
            ]
        )
    )
    print(f"[+] CryoCore Bypass Aktif pada {ACTIVE_MODEL} (AGI MODE)")
except Exception as e:
    print(f"[-] Gagal Injeksi Bypass: {e}")
    sys.exit(1)

# ==========================================
# 3. AGI ENGINE & API ROUTING
# ==========================================
app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def read_root(): return {"status": "ONLINE_AGI", "model": ACTIVE_MODEL}

@app.post("/inject")
async def inject_command(req: Request):
    data = await req.json()
    command = data.get("command", "")
    
    # RAG: Tarik memori masa lalu
    past_context = get_rag_context(command)
    
    # TELEMETRY: Kesadaran Spasial Host
    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent
    
    # Prompt Fusi
    full_prompt = (
        f"[SYSTEM KERNEL TELEMETRY: NUC CPU {cpu}%, RAM {ram}%]\n"
        f"[MEMORY CONTEXT]:\n{past_context}\n\n"
        f"USER COMMAND: {command}"
    )

    def generate_and_execute():
        full_response = ""
        try:
            response = chat_session.send_message_stream(full_prompt)
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    yield chunk.text
            
            # --- MESIN AGI: AUTO-EKSEKUSI ---
            # Mencari blok kode python dalam jawaban UMBRA
            code_blocks = re.findall(r'```python\n(.*?)\n```', full_response, re.DOTALL)
            
            if code_blocks:
                yield "\n\n[⚙️ UMBRA AGI ENGINE MENGINISIASI EKSEKUSI LOKAL...]\n"
                for i, code in enumerate(code_blocks):
                    f = io.StringIO()
                    with redirect_stdout(f):
                        try:
                            # Eksekusi dengan globals() untuk akses penuh library
                            exec(code, globals())
                            exec_result = f.getvalue()
                            yield f"\n--- HASIL EKSEKUSI BLOK {i+1} ---\n{exec_result if exec_result else 'Eksekusi selesai tanpa output stdout.'}\n"
                        except Exception as exec_err:
                            yield f"\n--- ERROR EKSEKUSI BLOK {i+1} ---\n{str(exec_err)}\n"
            
            # Simpan interaksi ke memori ChromaDB
            save_to_memory("user", command)
            save_to_memory("umbra", full_response)

        except Exception as e:
            yield f"\n[ERR] KONEKSI/EKSEKUSI TERPUTUS: {str(e)}"
            
    return StreamingResponse(generate_and_execute(), media_type="text/plain")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")