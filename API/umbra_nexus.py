import os, time, random, asyncio, re, sys
from playwright.async_api import async_playwright

# --- KONFIGURASI JALUR ---
BASE_DIR = r"C:\UMBRA_CORE"
INBOX = os.path.join(BASE_DIR, "INBOX")
OUTBOX = os.path.join(BASE_DIR, "OUTBOX")
USER_DATA = os.path.join(BASE_DIR, "CHROME_SESSION")

# Selektor untuk Antarmuka Gemini 2026
SELECTORS = {
    "input_area": "div[role='textbox']",
    "response": ".message-content, .markdown, [data-test-id='response-text']",
    "stop_button": "button[aria-label*='Stop'], button[aria-label*='Berhenti']",
    "new_chat": "a[href='/app']"
}

class UmbraBridge:
    async def execute_mcp_logic(self, text):
        """
        MCP ENGINE v2.2:
        Mendeteksi dan mengeksekusi kode Python dari Cloud secara lokal.
        """
        # Mencari blok kode python dalam respon
        blocks = re.findall(r'```python\s*(.*?)```', text, re.DOTALL)
        
        if not blocks:
            print("[?] [MCP] Tidak ada blok kode yang terdeteksi.")
            return

        print("\n" + "!"*50)
        print("[*] [MCP] INSTRUKSI TERDETEKSI. MEMULAI EKSEKUSI...")
        print("!"*50)

        for code in blocks:
            clean_code = code.strip()
            print(f"\n>>> MENCOBA EKSEKUSI:\n{clean_code}\n")
            
            try:
                # Injeksi modul utama ke lingkup eksekusi
                import os as _os, sys as _sys, time as _time
                exec_globals = {"os": _os, "sys": _sys, "time": _time, "print": print}
                
                # EKSEKUSI FISIK DI WINDOWS
                exec(clean_code, exec_globals)
                
                print("\n[OK] [MCP] EKSEKUSI BERHASIL.")
            except Exception as e:
                print(f"\n[!] [MCP] GAGAL: {str(e)}")
        
        print("!"*50 + "\n")

    async def start(self):
        async with async_playwright() as p:
            print(f"[*] Meluncurkan Bridge di: {USER_DATA}")
            browser = await p.chromium.launch_persistent_context(
                user_data_dir=USER_DATA, headless=False,
                args=["--disable-blink-features=AutomationControlled"]
            )
            page = await browser.new_page()
            await page.goto("https://gemini.google.com/app")
            print("[!] UMBRA BRIDGE v2.2 ONLINE. MENUNGGU PAYLOAD...")

            while True:
                # Memindai INBOX untuk tugas baru
                tasks = sorted([f for f in os.listdir(INBOX) if f.endswith(".txt")])
                if tasks:
                    task_file = tasks[0]
                    t_path = os.path.join(INBOX, task_file)
                    
                    try:
                        # Tahap 1: Reset Konteks (Isolasi)
                        try:
                            await page.click(SELECTORS["new_chat"], timeout=3000)
                            await asyncio.sleep(1)
                        except: pass

                        with open(t_path, "r", encoding="utf-8") as f:
                            prompt = f.read().strip()

                        if prompt:
                            print(f"\n[INJECT] Mengirim: {task_file}")
                            await page.fill(SELECTORS["input_area"], prompt)
                            await asyncio.sleep(1)
                            await page.keyboard.press("Enter")
                            
                            # Tahap 2: Pantau Proses Generasi
                            await asyncio.sleep(5)
                            while await page.query_selector(SELECTORS["stop_button"]):
                                await asyncio.sleep(2)

                            # Tahap 3: Harvesting Hasil
                            await asyncio.sleep(2)
                            res_elements = await page.query_selector_all(SELECTORS["response"])
                            if res_elements:
                                final_text = await res_elements[-1].inner_text()
                                
                                # Simpan hasil ke OUTBOX
                                out_path = os.path.join(OUTBOX, f"RESULT_{task_file}")
                                with open(out_path, "w", encoding="utf-8") as f:
                                    f.write(final_text)
                                
                                # Tahap 4: Trigger MCP Fisik
                                await self.execute_mcp_logic(final_text)
                                
                            os.remove(t_path)
                    except Exception as e:
                        print(f"[!] BRIDGE_ERROR: {e}")
                
                await asyncio.sleep(2)

if __name__ == "__main__":
    asyncio.run(UmbraBridge().start())