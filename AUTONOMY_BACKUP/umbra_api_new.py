"""
UMBRA GATEWAY V3.1 — Stable CLI Engine
Port: 8001
"""

import os, asyncio, uuid
from contextlib import asynccontextmanager
from fastapi import FastAPI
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

    async def launch(self):
        try:
            if not self.pw: self.pw = await async_playwright().start()
            
            self.browser = await self.pw.chromium.launch_persistent_context(
                user_data_dir=USER_DATA,
                headless=False, # Tetap False untuk monitoring
                executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                args=[
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--blink-settings=imagesEnabled=false', # Turbo Mode
                    '--disable-gpu'
                ]
            )
            
            self.page = self.browser.pages[0]
            print("[*] Menghubungkan ke Gemini (Turbo Mode)...")
            await self.page.goto("https://gemini.google.com/app", timeout=60000, wait_until="commit")
            await asyncio.sleep(2)
            print("[*] GATEWAY ONLINE - Port 8001 Siap menerima instruksi Commander.")
        except Exception as e:
            print(f"[!] GAGAL LAUNCH: {str(e)}")
            raise e

    async def process_task(self, prompt, reset=True):
        try:
            if not self.page or self.page.is_closed(): await self.launch()
            
            if reset:
                await self.page.goto("https://gemini.google.com/app", wait_until="commit")
                await asyncio.sleep(2)

            input_selector = "div[role='textbox']"
            await self.page.wait_for_selector(input_selector, timeout=15000)
            
            await self.page.click(input_selector)
            await self.page.fill(input_selector, "")
            await self.page.fill(input_selector, prompt)
            await self.page.keyboard.press("Enter")
            
            # --- TUNGGU HINGGA KODE SELESAI DIKETIK (LOGIKA BARU) ---
            print(f"[*] Awaiting full logic stream...")
            last_len = 0
            stable_count = 0
            
            for _ in range(60): # Maksimal 60 detik tunggu
                res_elements = await self.page.query_selector_all(".message-content, .markdown, [data-test-id='response-text']")
                if res_elements:
                    current_text = await res_elements[-1].evaluate("el => el.textContent")
                    current_len = len(current_text.strip())
                    
                    # Jika panjang teks tidak berubah dalam 3 kali pengecekan, berarti SELESAI
                    if current_len > 0 and current_len == last_len:
                        stable_count += 1
                    else:
                        stable_count = 0
                        
                    if stable_count >= 3 and current_len > 15: # Minimal 15 karakter
                        break
                        
                    last_len = current_len
                await asyncio.sleep(1.5) # Cek setiap 1.5 detik
            
            # Ambil hasil akhir setelah stabil
            res_elements = await self.page.query_selector_all(".message-content, .markdown, [data-test-id='response-text']")
            if res_elements:
                raw_text = await res_elements[-1].evaluate("el => el.textContent")
                return raw_text.strip()
            
            return "NO_RESPONSE"

        except Exception as e:
            print(f"[!] Gateway Failure: {str(e)}")
            return f"ERROR_KONEKSI: {str(e)}"

engine = GeminiEngine()

@asynccontextmanager
async def lifespan(app: FastAPI):
    await engine.launch()
    yield
    if engine.pw: await engine.pw.stop()

app = FastAPI(title="UMBRA_STABLE_GATEWAY", lifespan=lifespan)

class ChatRequest(BaseModel):
    prompt: str
    agent_name: str = "Common"
    reset_context: bool = True

@app.post("/v1/chat/completions")
async def chat_endpoint(req: ChatRequest):
    content = await engine.process_task(req.prompt, req.reset_context)
    return {"choices": [{"message": {"content": content}}]}

if __name__ == "__main__":
    # Bersihkan layar terminal
    os.system('cls' if os.name == 'nt' else 'clear')
    uvicorn.run(app, host="0.0.0.0", port=PORT, log_level="error") # Menyembunyikan log 200 OK agar bersih