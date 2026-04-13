import os, sys, asyncio, logging, re, json, io, requests
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai
from playwright.async_api import async_playwright

# Inisialisasi Environment & Library Biner
try:
    import PyPDF2
except ImportError:
    logging.critical("[!] PyPDF2 missing. Run: pip install PyPDF2")
    sys.exit(1)

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

# Konfigurasi Jalur Sistem
CORE_DIR = r"C:\UMBRA_CORE\DAEMON"
REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\CIVITAS_AUDIT"
os.makedirs(REPORTS_DIR, exist_ok=True)

# Endpoint Lokal (Ollama)
OLLAMA_URL = "http://localhost:11434/api/generate"
LOCAL_MODEL = "gemma2:2b"

# Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logging.getLogger("playwright").setLevel(logging.ERROR)

class GhostOsintEngine:
    """Mesin Pencari dan Perayap berbasis Headless Browser (Playwright)"""
    def __init__(self):
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"

    def search_dork(self, query, max_results=3):
        logging.info(f"[*] Phantom Hunt (Deep Search): {query}")
        urls = []
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
                for r in results:
                    if 'href' in r: urls.append(r['href'])
        except Exception as e:
            logging.error(f"  [-] Search Engine Error: {str(e)[:50]}")
        return urls

    async def scrape_url(self, browser_context, url):
        page = await browser_context.new_page()
        try:
            logging.info(f"  [>] Pembedahan Ghost: {url[:60]}...")
            
            # Handler untuk PDF / Download otomatis (BPK & LPSE)
            try:
                async with page.expect_download(timeout=8000) as download_info:
                    await page.goto(url, wait_until="commit", timeout=20000)
                
                download = await download_info.value
                temp_path = f"temp_{download.suggested_filename}"
                await download.save_as(temp_path)
                
                with open(temp_path, "rb") as f:
                    reader = PyPDF2.PdfReader(f)
                    text = " ".join([p.extract_text() for p in reader.pages[:5]])
                os.remove(temp_path)
                return f"[PDF_DATA] {text[:3000]}"
            
            except Exception as e:
                # Proses sebagai HTML Dinamis jika bukan download otomatis
                if "Download is starting" not in str(e):
                    await page.goto(url, wait_until="networkidle", timeout=30000)
                    await asyncio.sleep(2) 
                    
                html = await page.content()
                soup = BeautifulSoup(html, 'html.parser')
                for s in soup(["script", "style", "nav", "footer", "header"]): s.extract()
                return f"[WEB_DATA] {soup.get_text(separator=' ', strip=True)[:2500]}"

        except Exception as e:
            logging.warning(f"  [!] Skip URL: {url[:40]}... (DNS/Timeout/WAF)")
            return ""
        finally:
            await page.close()

class CivitasNexusV3:
    """Orkestrator Audit dengan Dual-Brain (Gemini Cloud + Ollama Local)"""
    def __init__(self):
        self.api_keys = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
        self.model = "gemini-2.5-flash"
        self.current_key = 0
        self.client = self._init_client()
        self.osint = GhostOsintEngine()

    def _init_client(self):
        try: return genai.Client(api_key=self.api_keys[self.current_key])
        except Exception: return None

    async def _ask_ai(self, prompt, is_json=False):
        """Logika Hybrid: Coba Gemini (Rotasi), jika limit panggil Ollama Lokal."""
        # 1. COBA GEMINI (Kunci Arsitek)
        for attempt in range(len(self.api_keys)):
            try:
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model=self.model, contents=prompt))
                if res.text:
                    if is_json:
                        match = re.search(r'```json\s*(.*?)\s*```', res.text, re.DOTALL)
                        return json.loads(match.group(1)) if match else None
                    return res.text
            except Exception as e:
                if "429" in str(e):
                    logging.warning(f"[!] API Limit ({self.api_keys[self.current_key][:10]}). Merotasi kunci...")
                    self.current_key = (self.current_key + 1) % len(self.api_keys)
                    self.client = self._init_client()
                    await asyncio.sleep(3)
                else: break

        # 2. FALLBACK KE OLLAMA (Local Core - Tanpa Limit/Tanpa CC)
        logging.warning("[!] GEMINI LIMIT. MENGAKTIVASI LOGIKA LOKAL (OLLAMA)...")
        try:
            payload = {"model": LOCAL_MODEL, "prompt": prompt, "stream": False}
            response = requests.post(OLLAMA_URL, json=payload, timeout=90)
            if response.status_code == 200:
                res_text = response.json().get("response")
                if is_json:
                    try: 
                        json_match = re.search(r'\{.*\}', res_text, re.DOTALL)
                        return json.loads(json_match.group()) if json_match else None
                    except: pass
                return res_text
        except Exception as e:
            logging.error(f"[-] Ollama tidak merespon: {e}. Pastikan 'ollama serve' aktif.")
        
        return None

    async def analyze_policy_autonomous(self, input_text):
        print("\n[>>] PHASE 1: SINTESIS KARTEL DORK (MULTI-CORE)...")
        p1 = f"""Tugas: Buat 4 Dork OSINT untuk membongkar anomali proyek: {input_text}
        Gunakan site:lpse.*.go.id, site:sirup.lkpp.go.id, dan site:bpk.go.id.
        Output WAJIB JSON: {{"subject": "nama_target", "dorks": [ {{"query": "string_dork"}} ] }}"""
        
        data = await self._ask_ai(p1, is_json=True)
        if not data: return print("[-] Kegagalan Kognitif: Tidak ada otak AI yang merespon.")
        
        subject = data.get("subject", "UNKNOWN_TARGET")
        print(f"[*] Subjek: {subject}\n[>>] PHASE 2: GHOST HUNTING (JS RENDER & PDF)...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=self.osint.user_agent)
            
            scraped_data = []
            for dork_entry in data.get("dorks", []):
                # Ekstraksi Query yang aman dari format dict atau string
                query = dork_entry.get("query") if isinstance(dork_entry, dict) else dork_entry
                if not query: continue
                
                urls = self.osint.search_dork(query)
                for u in urls:
                    content = await self.osint.scrape_url(context, u)
                    if content: scraped_data.append(f"SRC: {u}\nDATA: {content}\n---")
            
            await browser.close()

        raw_intel = "\n".join(scraped_data) if scraped_data else "NIHIL. Obfuskasi informasi publik terdeteksi kuat."

        print("\n[>>] PHASE 3: THE APEX VERDICT (AGGRESSIVE REASONING)...")
        p3 = f"""Kamu adalah Auditor APEX dengan Logika Finalitas.
        TARGET: {input_text}
        DATA TERKUMPUL: {raw_intel}
        
        TUGAS:
        1. IDENTIFIKASI VENDOR & PEJABAT: Sebutkan entitas yang terdeteksi.
        2. ANALISA ANOMALI: Jika data NIHIL, jelaskan mengapa ketiadaan transparansi ini adalah indikator High-Risk/Penyimpangan.
        3. VERDICT: Berikan skor risiko 0-100%. Ketiadaan data pada proyek publik wajib diberi skor 80-95%."""
        
        report = await self._ask_ai(p3)
        if report:
            print("\n" + "="*80 + f"\n{report}\n" + "="*80)
            self._save(subject, report)

    def _save(self, subject, text):
        clean_name = re.sub(r'[^A-Za-z0-9]', '_', subject)[:40]
        fp = os.path.join(REPORTS_DIR, f"CIVITAS_HYBRID_{clean_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(fp, "w", encoding="utf-8") as f: f.write(text)
        print(f"[💾] Finalitas Tersimpan: {fp}")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("[ CIVITAS NEXUS v3.7 : LOCAL POWER ARCHITECTURE ]")
    print("Masukkan Target/Konteks (Ketik 'SELESAI' di baris baru untuk eksekusi):")
    lines = []
    while True:
        try:
            line = sys.stdin.readline()
            if not line or "SELESAI" in line: break
            lines.append(line)
        except KeyboardInterrupt: break
    
    final_input = "".join(lines).strip()
    if final_input: 
        asyncio.run(CivitasNexusV3().analyze_policy_autonomous(final_input))