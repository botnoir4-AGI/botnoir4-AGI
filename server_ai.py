import os, json, requests, sys, re, time, asyncio
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from umbra_node import call_umbra # MENGHUBUNGKAN KE BRIDGE

# --- KONFIGURASI CORE ---
app = FastAPI(title="UMBRA TIER S - CLOUD POWERED")

class InjectRequest(BaseModel):
    command: str
    state_id: str = "default"
    use_self_correction: bool = True

def process_logic_via_gemini(prompt):
    """
    MENGGANTIKAN OLLAMA:
    Mengirimkan beban kognitif Tier S ke Gemini Bridge.
    """
    print(f"[*] [TIER_S] Routing kognisi ke Cloud Bridge...")
    
    # Menambahkan layer logika Tier S sebelum dikirim ke Cloud
    enhanced_prompt = f"""
[UMBRA_TIER_S_LOGIC_ACTIVE]
CONTEXT: High-Level Analytical Request.
INPUT: {prompt}
GOAL: Lakukan dekonstruksi kausalitas dan mapping entitas secara mendalam.
    """.strip()
    
    return call_umbra(enhanced_prompt, silent=True)

@app.post("/inject")
async def inject(request: InjectRequest):
    """
    ENDPOINT UTAMA:
    Sekarang menggunakan Gemini sebagai backend kognitifnya.
    """
    print(f"\n[!] TIER S INJECTION RECEIVED: {request.state_id}")
    
    try:
        # Eksekusi kognisi via Gemini Bridge
        # Karena call_umbra sinkron (file-based), kita jalankan di thread agar tidak memblokir FastAPI
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, process_logic_via_gemini, request.command)
        
        # Simulasi streaming agar tetap kompatibel dengan front-end yang kamu buat
        async def stream_result():
            # Pecah hasil per kalimat untuk simulasi streaming
            chunks = result.split(". ")
            for chunk in chunks:
                yield f"{chunk}. \n"
                await asyncio.sleep(0.1)
        
        return StreamingResponse(stream_result(), media_type="text/plain")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Sovereign Core Error: {str(e)}")

# --- STARTUP INFO ---
if __name__ == "__main__":
    import uvicorn
    print("="*60)
    print("🚀 UMBRA TIER S - CLOUD INTEGRATED (NO LOCAL AI)")
    print("="*60)
    print("STATUS:")
    print("✅ Logic: Gemini Cloud Bridge (via umbra_node)")
    print("✅ PC Load: MINIMAL (Browser Only)")
    print("✅ Port: 8000")
    print("="*60)
    uvicorn.run(app, host="0.0.0.0", port=8000)