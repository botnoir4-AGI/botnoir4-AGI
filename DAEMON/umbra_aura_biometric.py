import os, sys, asyncio, logging, re, json, io, requests
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai
from playwright.async_api import async_playwright

# Inisialisasi Environment
if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

# Konfigurasi Direktori
CORE_DIR = r"C:\UMBRA_CORE\DAEMON"
REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\AURA_PROFILING"
os.makedirs(REPORTS_DIR, exist_ok=True)

# API & Endpoint
GEMINI_KEYS = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
OLLAMA_URL = "http://localhost:11434/api/generate"
LOCAL_MODEL = "gemma2:2b"

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logging.getLogger("playwright").setLevel(logging.ERROR)

class AuraGhostBrowser:
    """Indera Penglihatan Aktif untuk Aura v2.0"""
    def __init__(self):
        self.user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"

    async def active_scan(self, context, url):
        page = await context.new_page()
        try:
            logging.info(f"  [>] Scanning Behavioral Trace: {url[:60]}...")
            await page.goto(url, wait_until="networkidle", timeout=30000)
            
            # Ekstraksi Data: Teks, Timestamp (jika ada), dan Struktur Meta
            content = await page.content()
            soup = BeautifulSoup(content, 'html.parser')
            
            # Cari indikator aktivitas (biasanya dalam elemen time atau class khusus)
            timestamps = [t.get('datetime') or t.get_text() for t in soup.find_all(['time', 'span']) if '202' in (t.get('datetime') or t.get_text())]
            
            # Bersihkan elemen sampah
            for s in soup(["script", "style", "nav", "footer"]): s.extract()
            raw_text = soup.get_text(separator=' ', strip=True)[:3000]
            
            return {
                "url": url,
                "data": raw_text,
                "activity_traces": timestamps[:5]
            }
        except Exception as e:
            logging.warning(f"  [!] Scan Failed: {url[:30]} ({str(e)[:30]})")
            return None
        finally:
            await page.close()

class AuraBiometricV2:
    def __init__(self):
        self.current_key = 0
        self.client = self._init_client()
        self.ghost = AuraGhostBrowser()

    def _init_client(self):
        try: return genai.Client(api_key=GEMINI_KEYS[self.current_key])
        except: return None

    async def _ask_ai(self, prompt, is_json=False):
        """Orkestrator Kognitif: Gemini -> Ollama Fallback."""
        for _ in range(len(GEMINI_KEYS)):
            try:
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model="gemini-2.5-flash", contents=prompt))
                if res.text:
                    if is_json:
                        match = re.search(r'```json\s*(.*?)\s*```', res.text, re.DOTALL)
                        if match: return json.loads(match.group(1))
                    return res.text
            except Exception as e:
                if "429" in str(e):
                    self.current_key = (self.current_key + 1) % len(GEMINI_KEYS)
                    self.client = self._init_client()
                    await asyncio.sleep(2)
                else: break

        # Fallback Lokal
        try:
            payload = {"model": LOCAL_MODEL, "prompt": prompt, "stream": False}
            response = requests.post(OLLAMA_URL, json=payload, timeout=60)
            if response.status_code == 200:
                res_text = response.json().get("response")
                if is_json:
                    try: return json.loads(re.search(r'\{.*\}', res_text, re.DOTALL).group())
                    except: pass
                return res_text
        except: pass
        return None

    async def dissect_target(self, target_name):
        print(f"\n[AURA v2.0] TARGET ACQUISITION: {target_name}")
        print("[>>] PHASE 1: TARGET DORKING (BEHAVIORAL FOCUS)...")
        
        p1 = f"""Tugas: Buat 5 Dork OSINT untuk memetakan kerentanan individu: {target_name}.
        Fokus pada: jejak digital lama, dokumen PDF, keterlibatan organisasi, dan profil profesional.
        Output JSON: {{"dorks": ["query1", "query2"]}}"""
        
        dork_data = await self._ask_ai(p1, is_json=True)
        if not dork_data: return print("[-] Gagal mensintesis strategi pencarian.")

        print("[>>] PHASE 2: GHOST SCANNING (ACTIVE TRACING)...")
        scanned_samples = []
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(user_agent=self.ghost.user_agent)
            
            with DDGS() as ddgs:
                for dork in dork_data.get("dorks", []):
                    urls = [r['href'] for r in ddgs.text(dork, max_results=2) if 'href' in r]
                    for u in urls:
                        res = await self.ghost.active_scan(context, u)
                        if res: scanned_samples.append(res)
            
            await browser.close()

        print("[>>] PHASE 3: BIOMETRIC & VULNERABILITY MAPPING...")
        context_data = json.dumps(scanned_samples, indent=2)
        p3 = f"""Lakukan Pembedahan Kerentanan Individu (Vulnerability Mapping):
        TARGET: {target_name}
        DATA MENTAH: {context_data}
        
        TUGAS:
        1. DIGITAL BODY LANGUAGE: Analisa pola aktivitas dan reaktivitas target.
        2. NEXUS ANALYSIS: Siapa orang kunci di sekitar target?
        3. VULNERABILITY MATRIX:
           - EGO: Apa yang memicu rasa bangga/marah target?
           - LOGIC: Di mana letak kebohongan/inkonsistensi narasinya?
           - FINANCIAL: Apakah ada gap antara profil publik dan aset terdeteksi?
        4. DETERRENT VERDICT: Bagaimana cara menekan target ini agar kooperatif? Berikan skor risiko 0-100%."""

        final_verdict = await self._ask_ai(p3)
        if final_verdict:
            print("\n" + "A"*80 + f"\n{final_verdict}\n" + "A"*80)
            self._save(target_name, final_verdict)

    def _save(self, name, text):
        fp = os.path.join(REPORTS_DIR, f"AURA_V2_{name.replace(' ', '_')}_{datetime.now().strftime('%H%M%S')}.txt")
        with open(fp, "w", encoding="utf-8") as f: f.write(text)
        print(f"[💾] Peta Kerentanan Disimpan: {fp}")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("[ AURA BIOMETRIC v2.0 : ACTIVE VULNERABILITY SCANNER ]")
    target = input("Masukkan Nama/Profil Target: ")
    if target: asyncio.run(AuraBiometricV2().dissect_target(target))