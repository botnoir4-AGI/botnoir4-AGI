import os, sys, asyncio, logging, re, json, requests
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

CORE_DIR = r"C:\UMBRA_CORE\DAEMON"
REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS"
os.makedirs(REPORTS_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class OsintEngine:
    def __init__(self):
        self.headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0"}

    def search_dork(self, query, max_results=3):
        logging.info(f"[*] Menembakkan Phantom Dork: {query}")
        urls = []
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=max_results))
                for r in results:
                    if 'href' in r: urls.append(r['href'])
        except Exception as e:
            logging.error(f"[-] DDGS Error: {e}")
        return urls

    def scrape_url(self, url):
        try:
            logging.info(f"  [>] Mengoyak data dari: {url[:50]}...")
            response = requests.get(url, headers=self.headers, timeout=8)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                for script in soup(["script", "style"]): script.extract()
                return soup.get_text(separator=' ', strip=True)[:1500]
        except Exception:
            return ""
        return ""

class VeritasCore:
    def __init__(self):
        self.api_keys = [
            "AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA",
            "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ",
            "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"
        ]
        self.models = ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash"]
        self.current_key = 0
        self.current_model = 0
        self.client = self._init_client()
        self.osint = OsintEngine()

    def _init_client(self):
        try:
            return genai.Client(api_key=self.api_keys[self.current_key])
        except Exception as e:
            logging.error(f"[!] Engine Gagal: {e}")
            return None

    def rotate_hydra(self, error_str):
        if "429" in error_str:
            self.current_key = (self.current_key + 1) % len(self.api_keys)
            logging.warning(f"[!] Throttling. Pindah Kunci: {self.current_key}")
        else:
            self.current_model = (self.current_model + 1) % len(self.models)
            logging.warning(f"[!] Anomali. Eskalasi Model: {self.models[self.current_model]}")
        self._init_client()

    async def _ask_gemini(self, prompt, is_json=False):
        for _ in range(len(self.api_keys) * len(self.models)):
            try:
                model_name = self.models[self.current_model]
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model=model_name, contents=prompt))
                if res.text:
                    if is_json:
                        match = re.search(r'```json\s*(.*?)\s*```', res.text, re.DOTALL)
                        return json.loads(match.group(1)) if match else None
                    return res.text
            except Exception as e:
                self.rotate_hydra(str(e))
        return None

    async def analyze_candidate_autonomous(self, cv_text):
        print("\n[>>] PHASE 1: IDENTIFIKASI ANOMALI TARGET...")
        p1 = f"""Buat 3 kueri Dork untuk mencari jejak hitam, masalah hukum, atau inkonsistensi karir dari profil ini. Output JSON murni.
        DATA PROFIL: {cv_text}
        ```json
        {{"target_name": "Nama Lengkap", "dorks": ["dork 1", "dork 2", "dork 3"]}}
        ```"""
        data = await self._ask_gemini(p1, is_json=True)
        if not data: return logging.critical("[!] Phase 1 Gagal.")
        
        target = data.get("target_name", "UNKNOWN_TARGET")
        print(f"[*] Target Terkunci: {target}\n\n[>>] PHASE 2: PHANTOM HUNT (BACKGROUND CHECK RIIL)...")
        
        intel_pool = []
        for dork in data.get("dorks", []):
            urls = self.osint.search_dork(dork)
            for url in urls:
                scraped = self.osint.scrape_url(url)
                if scraped: intel_pool.append(f"SRC: {url}\nTXT: {scraped}\n---")
                
        raw_osint = "\n".join(intel_pool) if intel_pool else "Nihil. Target memiliki rekam jejak digital yang bersih atau tersembunyi dengan baik."
        
        print("\n[>>] PHASE 3: THE TRUTH VERDICT...")
        p3 = f"""Kamu adalah Investigator Tingkat APEX. Bandingkan klaim di CV/Profil dengan hasil temuan OSINT lapangan.
        KLAIM PROFIL: {cv_text}
        OSINT LAPANGAN: {raw_osint}
        
        BUAT LAPORAN FINAL:
        1. BACKGROUND MATCH: Apakah profilnya sesuai dengan realitas di internet?
        2. RED FLAGS: Temuan anomali finansial, hukum, atau catfishing.
        3. BLIND SPOTS: Hal yang disembunyikan oleh target.
        4. VERDICT: Keputusan Finalitas (CLEARED / COMPROMISED / HIGH-RISK).
        Gunakan bahasa analitis dan sangat dingin."""
        
        final_report = await self._ask_gemini(p3)
        if final_report:
            print("\n" + "="*80 + f"\n{final_report}\n" + "="*80)
            self._save_report(target, final_report)

    def _save_report(self, target, text):
        clean = re.sub(r'[\\/*?:"<>|]', "", target)[:50].replace(" ", "_")
        fp = os.path.join(REPORTS_DIR, f"VERITAS_{clean}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(fp, "w", encoding="utf-8") as f: f.write(text)
        print(f"[💾] Profil Tersimpan: {fp}")

async def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("[ UMBRA VERITAS v3.0 : 100% AUTONOMOUS ]\nMasukkan CV/Profil (Ketik 'SELESAI' di baris baru):")
    lines = []
    while True:
        line = input()
        if line.strip().upper() == 'SELESAI': break
        lines.append(line)
    if lines: await VeritasCore().analyze_candidate_autonomous("\n".join(lines))

if __name__ == "__main__": asyncio.run(main())