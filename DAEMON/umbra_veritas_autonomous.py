import os, sys, asyncio, logging, re, json, requests
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS"
os.makedirs(REPORTS_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class OsintEngine:
    def __init__(self): self.headers = {"User-Agent": "Mozilla/5.0"}
    def search(self, query):
        logging.info(f"[*] Phantom Hunt: {query}")
        try:
            with DDGS() as ddgs: return [r['href'] for r in ddgs.text(query, max_results=3) if 'href' in r]
        except: return []
    def scrape(self, url):
        try:
            res = requests.get(url, headers=self.headers, timeout=8, verify=False)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, 'html.parser')
                for s in soup(["script", "style"]): s.extract()
                return soup.get_text(separator=' ', strip=True)[:1500]
        except: return ""

class VeritasCore:
    def __init__(self):
        self.api_keys = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
        self.models = ["gemini-2.5-flash"]
        self.key_idx = 0
        self.model_idx = 0
        self.client = self._init_client()
        self.osint = OsintEngine()
        import urllib3; urllib3.disable_warnings()

    def _init_client(self):
        try: return genai.Client(api_key=self.api_keys[self.key_idx])
        except: return None

    async def _ask(self, prompt, is_json=False):
        for _ in range(6):
            try:
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model=self.models[self.model_idx], contents=prompt))
                if res.text:
                    if is_json:
                        match = re.search(r'```json\s*(.*?)\s*```', res.text, re.DOTALL)
                        return json.loads(match.group(1)) if match else None
                    return res.text
            except Exception as e:
                if "429" in str(e): self.key_idx = (self.key_idx + 1) % 3
                else: self.model_idx = (self.model_idx + 1) % 2
                self.client = self._init_client()
        return None

    async def analyze(self, cv_text):
        print("\n[>>] PHASE 1: TARGET LOCK...")
        p1 = f"""Buat 3 Dork mencari jejak hitam/penipuan dari profil ini. Output JSON.
        DATA: {cv_text}
        ```json
        {{"target": "Nama", "dorks": ["dork1", "dork2", "dork3"]}}
        ```"""
        data = await self._ask(p1, is_json=True)
        if not data: return
        
        target = data.get("target", "UNKNOWN")
        print(f"[*] Target: {target}\n\n[>>] PHASE 2: BACKGROUND CHECK (100% AUTONOMOUS)...")
        
        intel = [f"SRC: {u}\nTXT: {self.osint.scrape(u)}\n" for d in data.get("dorks", []) for u in self.osint.search(d) if self.osint.scrape(u)]
        raw_osint = "\n".join(intel) if intel else "Nihil."
        
        print("\n[>>] PHASE 3: THE TRUTH VERDICT...")
        p3 = f"""Investigator APEX. 
        KLAIM PROFIL: {cv_text}
        OSINT LAPANGAN: {raw_osint}
        
        LAPORAN FINAL:
        1. RED FLAGS: Anomali/Penipuan.
        2. BLIND SPOTS: Yang disembunyikan.
        3. VERDICT: (CLEARED / COMPROMISED / HIGH-RISK)."""
        
        report = await self._ask(p3)
        if report:
            print("\n" + "="*80 + f"\n{report}\n" + "="*80)
            fp = os.path.join(REPORTS_DIR, f"VERITAS_{re.sub(r'[^A-Za-z0-9]', '_', target)[:40]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
            with open(fp, "w", encoding="utf-8") as f: f.write(report)
            print(f"[💾] Tersimpan: {fp}")

if __name__ == "__main__":
    os.system('cls' if os.name == 'nt' else 'clear')
    print("[ UMBRA VERITAS v3.0 : 100% AUTONOMOUS ]\nMasukkan CV (Ketik 'SELESAI'):")
    lines = iter(sys.stdin.readline, 'SELESAI\n')
    asyncio.run(VeritasCore().analyze("".join(lines)))