import os, sys, asyncio, logging, re, json, requests
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai
from playwright.async_api import async_playwright

# Setup Lingkungan & Biner
try: import PyPDF2
except: sys.exit("[!] Critical Failure: PyPDF2 Required.")
if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\VERITAS_DETERRENT"
os.makedirs(REPORTS_DIR, exist_ok=True)
GEMINI_KEYS = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
OLLAMA_URL = "http://localhost:11434/api/generate"

class SovereignInfiltrator:
    """Infiltrator dengan logika Fuzzy dinamis berdasarkan input user."""
    def __init__(self, raw_input):
        self.raw_input = raw_input
        # Ekstrak kata kunci nama (Hanya kata dengan huruf besar di awal atau kata benda)
        self.keywords = [k.lower() for k in re.findall(r'[A-Z][a-z]+', raw_input) if len(k) > 2]
        self.ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"

    async def extract(self, context, url):
        page = await context.new_page()
        try:
            logging.info(f"  [>] Infiltrasi: {url[:60]}...")
            await page.goto(url, wait_until="domcontentloaded", timeout=30000)
            await asyncio.sleep(2)
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            for s in soup(["script", "style", "nav", "footer"]): s.extract()
            text = soup.get_text(separator=' ', strip=True)
            
            # DYNAMIC FUZZY MATCH
            matches = sum(1 for k in self.keywords if k in text.lower())
            if matches < 1: return f"[RELEVANCE_LOW] Tidak ada kata kunci target."
            return text[:8000]
        except: return ""
        finally: await page.close()

class VeritasV62:
    def __init__(self):
        self.current_key = 0
        self.client = genai.Client(api_key=GEMINI_KEYS[0])

    async def _reasoning(self, prompt, context="", depth=1):
        """Logika Subversif dengan FORCE FALLBACK ke Ollama."""
        instruct = "Kamu adalah Investigator APEX. Tugas: SINTESIS ANOMALI. Jangan bermain aman. Temukan titik hancur kausalitas."
        if depth > 1: instruct += "\nFAILSAFE: Analisa sebelumnya dangkal. Gali hubungan gelap yang disembunyikan!"

        # 1. COBA CLOUD (GEMINI)
        try:
            res = await asyncio.to_thread(lambda: self.client.models.generate_content(
                model="gemini-2.5-flash", 
                contents=f"{instruct}\n\nDATA:\n{context}\n\nPROMPT:\n{prompt}"
            ))
            if res.text: return res.text
        except Exception as e:
            logging.warning(f"[!] Cloud Refusal/Error: {str(e)[:50]}. MENGAKTIVASI OLLAMA...")

        # 2. FORCE FALLBACK (OLLAMA) - Tanpa Filter
        try:
            payload = {
                "model": "gemma2:2b", 
                "prompt": f"{instruct}\nDATA: {context}\nPROMPT: {prompt}", 
                "stream": False
            }
            response = requests.post(OLLAMA_URL, json=payload, timeout=120)
            if response.status_code == 200:
                return response.json().get("response")
        except:
            return "CRITICAL_COGNITIVE_FAILURE: Jalankan 'ollama serve'!"
        
        return "REASONING_ERROR"

    async def run(self, profile):
        print(f"\n[VERITAS v6.2] TARGET LOCK: {datetime.now().strftime('%H:%M:%S')}")
        infiltrator = SovereignInfiltrator(profile)
        
        # Phase 1: Dynamic Dorking
        p1 = f"Berdasarkan profil: '{profile}', buat 4 Dork OSINT agresif untuk sengketa tanah/mafia/hukum. Output JSON: {{\"dorks\": []}}"
        d_raw = await self._reasoning(p1)
        dorks = re.findall(r'\"(.*?)\"', d_raw) or [f"site:lpse.*.go.id {profile.split()[0]}"]

        # Phase 2: Ghost Penetration
        intel_pool = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=infiltrator.ua, ignore_https_errors=True)
            with DDGS() as ddgs:
                for d in dorks[:4]:
                    try:
                        urls = [r['href'] for r in ddgs.text(d, max_results=3)]
                        for u in urls:
                            data = await infiltrator.extract(context, u)
                            if data: intel_pool.append(f"SRC: {u}\nDATA: {data}\n---")
                    except: continue
            await browser.close()

        # Phase 3: Recursive Synthesis
        raw_intel = "\n".join(intel_pool) if intel_pool else "TARGET OBFUSCATION DETECTED. NO SURFACE DATA."
        print("[>>] MENGAKTIVASI RECURSIVE REASONING (FORCE MODE)...")
        
        v1 = await self._reasoning(f"Sintesiskan semua kerentanan dan titik hancur dari: {profile}", raw_intel)
        final = await self._reasoning(v1, raw_intel, depth=2)
        
        print("\n" + "V"*80 + f"\n{final}\n" + "V"*80)
        self._save(profile, final)

    def _save(self, target, text):
        clean = re.sub(r'[^A-Z]', '', target.upper())[:15]
        fn = f"VERITAS_V62_{clean}_{datetime.now().strftime('%H%M%S')}.txt"
        with open(os.path.join(REPORTS_DIR, fn), "w", encoding="utf-8") as f: f.write(text)
        print(f"[💾] Dossier Disimpan: {fn}")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("[ UMBRA VERITAS v6.2 : THE ABSOLUTE PREDATOR (FORCE FALLBACK) ]")
    print("Masukkan Profil Target. Ketik 'SELESAI' untuk eksekusi.")
    
    input_lines = []
    while True:
        line = sys.stdin.readline()
        if not line or "SELESAI" in line: break
        input_lines.append(line)
    
    final_input = "".join(input_lines).strip()
    if final_input:
        asyncio.run(VeritasV62().run(final_input))