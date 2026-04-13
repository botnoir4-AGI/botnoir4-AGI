import os, sys, asyncio, json, re, time
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import Modul Spesialis
from umbra_veritas import VeritasCore
from umbra_aura_biometric import AuraCore # PART 4: INTEGRASI AURA
from umbra_node import call_umbra # Fungsi sinkron untuk menunggu hasil Bridge

app = FastAPI(title="UMBRA TIER S // SWARM APEX")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class InjectRequest(BaseModel):
    command: str
    state_id: str = "default"

# Inisialisasi Indera Spesialis
veritas = VeritasCore()
aura = AuraCore() # Aktifkan Aura Core

@app.get("/")
async def health():
    return {"status": "ACTIVE", "mode": "SWARM_APEX_V2", "mcp": "ENABLED"}

@app.post("/inject")
async def inject(request: InjectRequest):
    """
    SWARM EXECUTION ENGINE v2.1:
    Mengelola alur kerja antar agen (Veritas -> Aura -> Satori).
    """
    print(f"\n[!] INCOMING COMMAND: {request.command[:50]}...")
    
    try:
        cmd_lower = request.command.lower()
        loop = asyncio.get_event_loop()
        
        # --- ALUR KERJA SWARM (MULTI-AGENT) ---
        
        # Jika perintah membutuhkan investigasi mendalam (Inkuisisi Penuh)
        if any(k in cmd_lower for k in ["siapa", "analisa", "cek", "investigasi"]):
            print("[*] [SWARM] Phase 1: Activating Agent VERITAS (OSINT Tracking)...")
            veritas_report = await veritas.inquisition(request.command)
            
            if "TIMEOUT" in veritas_report:
                return StreamingResponse(iter(["❌ [SWARM_ERROR] Agent Veritas timed out."]), media_type="text/plain")

            # --- PART 4: AKTIVASI AURA (PROFILING PSIKOLOGIS) ---
            print("[*] [SWARM] Phase 2: Activating Agent AURA (Vulnerability Mapping)...")
            # Aura memproses data dari Veritas untuk mencari celah ego/psikologis
            aura_report = await aura.profile_vulnerability(request.command, veritas_report)

            # --- PHASE 3: FINAL VERDICT (SATORI) ---
            print("[*] [SWARM] Phase 3: Activating Agent SATORI (Strategy/Finality)...")
            
            swarm_prompt = f"""
[UMBRA_SWARM_APEX_PROTOCOL]
CONTEXT_VERITAS: {veritas_report[:2000]}
CONTEXT_AURA: {aura_report[:2000]}
TARGET: {request.command}

TASK:
1. Berikan 'Vonis Strategis' final yang menggabungkan fakta OSINT dan kerentanan psikologis.
2. Identifikasi 'Point of No Return' untuk target.
3. Jika diperlukan intervensi fisik, berikan blok ```python untuk MCP.
            """.strip()
            
            final_report = await loop.run_in_executor(None, call_umbra, swarm_prompt, True)
            
            output = f"### [AGENT_VERITAS_DOSSIER]\n{veritas_report}\n\n### [AGENT_AURA_PROFILING]\n{aura_report}\n\n### [AGENT_SATORI_VERDICT]\n{final_report}"
            
        else:
            # Perintah Langsung (Single Agent)
            print("[*] [SWARM] Routing Direct Task to Bridge...")
            output = await loop.run_in_executor(None, call_umbra, request.command, True)

        # --- STREAMING OUTPUT KE UI ---
        async def stream_generator():
            for line in output.split("\n"):
                if line.strip():
                    yield f"{line}\n"
                    await asyncio.sleep(0.01)
        
        return StreamingResponse(stream_generator(), media_type="text/plain")

    except Exception as e:
        print(f"[!] SWARM_CRITICAL_FAILURE: {str(e)}")
        return StreamingResponse(iter([f"❌ CORE_ERROR: {str(e)}"]), media_type="text/plain")

if __name__ == "__main__":
    import uvicorn
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*60)
    print(" 🚀 UMBRA TIER S : SWARM APEX ORCHESTRATOR v2.1")
    print("="*60)
    uvicorn.run(app, host="0.0.0.0", port=8000)