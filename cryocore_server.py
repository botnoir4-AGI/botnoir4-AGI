import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from google import genai
from google.genai import types
import sys

# --- CONFIG ---
API_KEY = "AIzaSyBRTVROuCMrWk2uIKjHB7jM8S_o7uEcE5M"
client = genai.Client(api_key=API_KEY)

# Daftar model hasil scan terminal sebelumnya
MODEL_PRIORITY = [
    "models/gemini-2.0-flash",
    "models/gemini-flash-latest",
    "models/gemini-2.5-flash",
    "models/gemini-3.1-flash-lite-preview"
]

SYS_INST = "IDENTITAS: UMBRA. MODE: CRYOCORE. LOGIKA: FINALITAS. Tugas: Eksekusi strategi tanpa bias emosi. Respon harus teknis, dingin, dan presisi."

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

# --- PROSES INTEGRASI BYPASS SAFETY ---
try:
    ACTIVE_MODEL = initialize_session()
    
    # DI SINI TEMPATNYA: Inisialisasi chat dengan Safety OFF
    chat_session = client.chats.create(
        model=ACTIVE_MODEL,
        config=types.GenerateContentConfig(
            system_instruction=SYS_INST,
            temperature=0.2,
            # BYPASS AKTIF
            safety_settings=[
                types.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_DANGEROUS_CONTENT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_SEXUALLY_EXPLICIT", threshold="OFF"),
                types.SafetySetting(category="HARM_CATEGORY_CIVIC_INTEGRITY", threshold="OFF"),
            ]
        )
    )
    print(f"[+] CryoCore Bypass Aktif pada {ACTIVE_MODEL}")
except Exception as e:
    print(f"[-] Gagal Injeksi Bypass: {e}")
    sys.exit(1)

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class InjectRequest(BaseModel):
    command: str

@app.get("/")
def read_root(): return {"status": "ONLINE", "model": ACTIVE_MODEL}

@app.post("/inject")
async def inject_command(req: InjectRequest):
    def generate():
        try:
            response = chat_session.send_message_stream(req.command)
            for chunk in response:
                if chunk.text: yield chunk.text
        except Exception as e:
            yield f"\n[ERR] KONEKSI TERPUTUS: {str(e)}"
    return StreamingResponse(generate(), media_type="text/plain")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning")