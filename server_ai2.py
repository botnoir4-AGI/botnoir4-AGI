import os, sys, asyncio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from umbra_veritas import VeritasCore
from umbra_aura_biometric import AuraCore
from umbra_node import call_umbra

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Req(BaseModel):
    command: str

veritas = VeritasCore()
aura = AuraCore()

@app.post("/inject")
async def inject(req: Req):
    cmd = req.command.lower()
    if "siapa" in cmd or "analisa" in cmd or "target" in cmd:
        v_rep = await veritas.inquisition(req.command)
        a_rep = await aura.profile_vulnerability(req.command, v_rep)
        
        # Format string aman (tanpa triple quotes)
        p = "TARGET: " + req.command + "\n"
        p += "DATA: " + str(v_rep)[:2000] + "\n"
        p += "PSYCH: " + str(a_rep)[:2000] + "\n"
        p += "TASK: Berikan vonis. WAJIB tulis kode python di blok"