import os, sys, asyncio, logging, re, json, requests
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai

# Meredam Noise Terminal (Bungkam log HTTP & Library Eksternal)
logging.getLogger("google").setLevel(logging.WARNING)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\GHOST_TRACE"
os.makedirs(REPORTS_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(message)s') # Format log dipersingkat

class GhostScraper:
    def __init__(self):
        self.headers = {"User-Agent": "Mozilla/5.0"}
    def hunt(self, q):
        logging.info(f"[*] Phantom Hunt: {q}")
        try:
            with DDGS() as ddgs: return [r['href'] for r in ddgs.text(q, max_results=2) if 'href' in r]
        except: return []
    def rip(self, u):
        try:
            res = requests.get(u, headers=self.headers, timeout=8, verify=False)
            if res.status_code == 200:
                soup = BeautifulSoup(res.text, 'html.parser')
                for s in soup(["script", "style"]): s.extract()
                return soup.get_text(separator=' ', strip=True)[:1000] # Kurangi beban token
        except: return ""

class UmbraGhostTrace:
    def __init__(self):
        self.api_keys = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
        self.current_key = 0
        self.client = self._init_client()
        self.osint = GhostScraper() # [PATCH] MESIN PENGOYAK TELAH DIPASANG
        import urllib3; urllib3.disable_warnings()

    def _init_client(self):
        try: return genai.Client(api_key=self.api_keys[self.current_key])
        except: return None

    async def _ask(self, prompt, is_json=False):
        for _ in range(3): # Kurangi retry loop agar tidak boros kuota
            try:
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model="gemini-2.5-flash", contents=prompt))
                if res.text:
                    if is_json:
                        match = re.search(r'```json\s*(.*?)\s*```', res.text, re.DOTALL)
                        return json.loads(match.group(1)) if match else None
                    return res.text
            except Exception as e:
                if "429" in str(e):
                    self.current_key = (self.current_key + 1) % len(self.api_keys)
                    self.client = self._init_client()
        return None

    async def map_nexus_autonomous(self, a, b):
        print(f"\n[>>] GHOST PHASE 1: VEKTOR {a} <-> {b}...")
        p1 = f"""Buat 3 Dork agresif mencari hubungan tersembunyi, aliran dana, atau korupsi antara {a} dan {b}. Output JSON murni.
        ```json
        {{"dorks": ["dork1", "dork2", "dork3"]}}
        ```"""
        data = await self._ask(p1, is_json=True)
        if not data: return logging.error("[!] Ghost Phase 1 Gagal.")
        
        print("[>>] GHOST PHASE 2: PHANTOM EXTRACTION...")
        intel = [f"SRC: {u}\nDATA: {self.osint.rip(u)}\n" for d in data.get("dorks", []) for u in self.osint.hunt(d) if self.osint.rip(u)]
        
        print("[>>] GHOST PHASE 3: SHADOW VERDICT (FLASH-ONLY)...")
        p3 = f"""Analisa Hubungan Tersembunyi:
        TARGET A: {a} | TARGET B: {b}
        DATA LAPANGAN: {" ".join(intel)}
        
        TUGAS: Bongkar 'Nexus' mereka. Adakah indikasi kolusi? Sangat analitis dan singkat."""
        final_text = await self._ask(p3)
        
        if final_text:
            print("\n" + "="*60 + f"\n{final_text}\n" + "="*60)
            fp = os.path.join(REPORTS_DIR, f"GHOST_NEXUS_{a[:15]}_{b[:15]}.txt")
            with open(fp, "w", encoding="utf-8") as f: f.write(final_text)

if __name__ == "__main__":
    # Jika dijalankan melalui terminal manual (oleh Arsitek)
    if sys.stdin.isatty():
        os.system('cls' if os.name == 'nt' else 'clear')
        print("[ UMBRA GHOST-TRACE v3.1 : MANUAL OVERRIDE ]")
        a = input("[>] MASUKKAN TARGET A: ").strip()
        b = input("[>] MASUKKAN TARGET B: ").strip()
        if a and b:
            asyncio.run(UmbraGhostTrace().map_nexus_autonomous(a, b))
    # Jika dijalankan oleh Swarm via Subprocess (Piped input)
    else:
        lines = sys.stdin.read().splitlines()
        if len(lines) >= 2: 
            asyncio.run(UmbraGhostTrace().map_nexus_autonomous(lines[0], lines[1]))