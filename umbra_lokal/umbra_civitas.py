import os, sys, asyncio, logging, re, json, requests, ssl
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS

# [PATCH] Global SSL Bypass & Terminal Encoding
ssl._create_default_https_context = ssl._create_unverified_context
if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

# Meredam noise library
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

class OsintEngine:
    def __init__(self):
        # Header lebih manusiawi untuk menghindari 403
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
        }

    def search_dork(self, query, max_results=3):
        logging.info(f"[*] Scanning Vektor: {query}")
        urls = []
        try:
            # Menggunakan timeout dan mematikan verifikasi SSL pada DDGS
            with DDGS(timeout=20) as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
                for r in results:
                    if 'href' in r: urls.append(r['href'])
        except Exception as e:
            logging.error(f"[-] OSINT Blocked/Error: {e}")
        return urls

    def scrape_url(self, url):
        try:
            res = requests.get(url, headers=self.headers, timeout=10, verify=False)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, 'html.parser')
                for s in soup(["script", "style", "nav", "footer"]): s.extract()
                return soup.get_text(separator=' ', strip=True)[:2000]
        except: return ""
        return ""

class CivitasNexus:
    def __init__(self):
        self.model = "phi3:latest"
        self.endpoint = "http://localhost:11434/api/generate"
        self.osint = OsintEngine()

    async def _call_logic(self, prompt, force_json=False):
        payload = {"model": self.model, "prompt": prompt, "stream": False}
        if force_json: payload["format"] = "json"
        
        try:
            r = await asyncio.to_thread(lambda: requests.post(self.endpoint, json=payload, timeout=500))
            if r.status_code == 200:
                out = r.json().get("response", "")
                if force_json:
                    try: return json.loads(out)
                    except:
                        m = re.search(r'\{.*\}', out, re.DOTALL)
                        return json.loads(m.group(0)) if m else None
                return out
        except Exception as e:
            logging.error(f"[-] Logic Engine Offline: {e}")
        return None

    async def execute_audit(self, policy):
        print(f"\n[>>] PHASE 1: GENERATING AGGRESSIVE DORKS...")
        # Prompt Fase 1 diperketat agar tidak menghasilkan dork "lemah"
        p1 = f"""[SYSTEM: CryoCore] Analisis kebijakan: {policy}. 
        Buat 3 dork spesifik untuk membongkar: lobi vendor, afiliasi politik, dan celah korupsi.
        Output JSON: {{"subject": "str", "dorks": ["str", "str", "str"]}}"""
        
        data = await self._call_logic(p1, force_json=True)
        if not data: return print("[!] Gagal menginisialisasi Dork.")

        print(f"[*] Target: {data['subject']}\n[>>] PHASE 2: HARVESTING RAW DATA...")
        raw_intel = []
        for d in data['dorks']:
            for u in self.osint.search_dork(d):
                content = self.osint.scrape_url(u)
                if content: raw_intel.append(f"SOURCE: {u}\nDATA: {content}\n---\n")
        
        intel_str = "".join(raw_intel) if raw_intel else "No OSINT found. Use pure deductive logic."

        print("[>>] PHASE 3: APEX VERDICT (NO-SAFETY MODE)...")
        # Prompt Fase 3 di-overclock untuk presisi tinggi
        p3 = f"""[SYSTEM: UMBRA_APEX]
        KEBIJAKAN: {policy}
        DATA LAPANGAN: {intel_str}
        
        TUGAS: Bongkar kebijakan ini dengan dingin.
        1. CUI BONO: Sebutkan spesifik entitas yang diuntungkan (jangan gunakan kata 'mungkin').
        2. FRACTURE POINTS: Di mana letak bypass hukumnya?
        3. VERDICT: Berikan skor probabilitas korupsi (0-100%). Jika ada Penunjukan Langsung/Bypass Amdal, skor minimal 85%. Berikan alasan yang tajam."""
        
        report = await self._call_logic(p3)
        if report:
            print(f"\n{'='*80}\n{report}\n{'='*80}")
            self._save(data['subject'], report)

    def _save(self, s, t):
        path = r"C:\UMBRA_CORE\REPORTS\CIVITAS_AUDIT"
        os.makedirs(path, exist_ok=True)
        fn = os.path.join(path, f"CIVITAS_APEX_{datetime.now().strftime('%H%M%S')}.txt")
        with open(fn, "w", encoding="utf-8") as f: f.write(t)
        print(f"[💾] Report: {fn}")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("[ UMBRA CIVITAS v3.2 : TUNED & OVERCLOCKED ]")
    print("Masukkan Teks Kebijakan (Ketik 'SELESAI'):")
    user_input = []
    while True:
        line = sys.stdin.readline()
        if line.strip() == "SELESAI": break
        user_input.append(line)
    asyncio.run(CivitasNexus().execute_audit(" ".join(user_input)))