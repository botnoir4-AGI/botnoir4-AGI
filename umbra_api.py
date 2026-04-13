"""
UMBRA GATEWAY V4.0 — Adaptive Nexus & Auto-Heal
Port: 8001
"""

import os, asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from playwright.async_api import async_playwright
import uvicorn

USER_DATA = r"C:\UMBRA_CORE\CHROME_SESSION"
PORT = 8001 

class GeminiEngine:
    def __init__(self):
        self.page = None
        self.browser = None
        self.pw = None
        self.lock = asyncio.Lock()

    async def launch(self):
        try:
            if not self.pw: self.pw = await async_playwright().start()
            
            self.browser = await self.pw.chromium.launch_persistent_context(
                user_data_dir=USER_DATA,
                headless=True,
                executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--blink-settings=imagesEnabled=false',
                    '--disable-gpu',
                    '--mute-audio'
                ]
            )
            
            self.page = self.browser.pages[0]
            await self.page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            print("[*] Gateway Online - Mengamankan Nexus...")
            await self.page.goto("https://gemini.google.com/app", timeout=60000, wait_until="domcontentloaded")
            await asyncio.sleep(2)
        except Exception as e:
            print(f"[!] FATAL KONEKSI: {str(e)}")
            await self.shutdown()

    async def shutdown(self):
        try:
            if self.browser: await self.browser.close()
            if self.pw: await self.pw.stop()
        except: pass
        self.page = self.browser = self.pw = None

    async def process_task(self, prompt, reset=True):
        async with self.lock:
            try:
                if not self.page or self.page.is_closed(): await self.launch()
                if not self.page: return "GATEWAY_ERROR: Gagal inisialisasi browser."

                if reset:
                    await self.page.goto("https://gemini.google.com/app", wait_until="domcontentloaded")
                    await asyncio.sleep(1)

                # ADAPTIVE LOCATOR: Tahan banting dari perubahan UI
                target_input = None
                for selector in ["rich-textarea > div", "div[role='textbox']", "textarea"]:
                    try:
                        target_input = await self.page.wait_for_selector(selector, timeout=4000)
                        if target_input: break
                    except: continue
                
                if not target_input:
                    return "GATEWAY_ERROR: UI Blindspot. Input textbox tidak ditemukan."

                await target_input.click()
                await target_input.fill("")
                await target_input.fill(prompt)
                await self.page.keyboard.press("Enter")
                
                # ADAPTIVE WAIT: Mengawasi DOM, bukan sekadar sleep
                await asyncio.sleep(1.5)
                for _ in range(120): 
                    stop_btn = await self.page.query_selector("button[aria-label*='Stop'], button[aria-label*='Berhenti'], .generating-indicator")
                    if not stop_btn: break
                    await asyncio.sleep(1)
                
                # ADAPTIVE HARVESTING: Tangkap semua node teks
                for selector in ["message-content", ".message-content", "[data-test-id='response-text']", "div.markdown"]:
                    elements = await self.page.query_selector_all(selector)
                    if elements:
                        return await elements[-1].inner_text()
                
                return "GATEWAY_ERROR: Eksekusi berhasil, tapi output tidak terbaca."
            
            except Exception as e:
                await self.shutdown() # Force restart di request berikutnya
                return f"GATEWAY_CRITICAL: {str(e)}"

engine = GeminiEngine()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await engine.launch()
    yield
    await engine.shutdown()

app = FastAPI(title="UMBRA_NEXUS_GATEWAY", lifespan=lifespan)

class ChatRequest(BaseModel):
    prompt: str
    agent_name: str = "Common"
    reset_context: bool = True

@app.post("/v1/chat/completions")
async def chat_endpoint(req: ChatRequest):
    content = await engine.process_task(req.prompt, req.reset_context)
    # GATEWAY DIJAMIN SELALU MENGEMBALIKAN STRUKTUR INI
    return {"choices": [{"message": {"content": content}}]}

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # MENANGKAP SEMUA ERROR FASTAPI AGAR TETAP MEMBERIKAN FORMAT "CHOICES"
    return JSONResponse(
        status_code=200, 
        content={"choices": [{"message": {"content": f"GATEWAY_SERVER_ERROR: {str(exc)}"}}] }
    )

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="error")