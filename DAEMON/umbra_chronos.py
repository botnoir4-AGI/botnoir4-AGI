import os, sys, asyncio, logging, re, json, random
from datetime import datetime
from google import genai

if sys.platform == 'win32': sys.stdout.reconfigure(encoding='utf-8')

REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\CHRONOS_SIMULATION"
os.makedirs(REPORTS_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class ChronosSatori:
    def __init__(self):
        self.api_keys = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
        self.models = ["gemini-2.5-flash","gemini-2.5-flash-lite"]
        self.k_idx = 0
        self.m_idx = 0
        self.client = self._init_client()

    def _init_client(self):
        try: return genai.Client(api_key=self.api_keys[self.k_idx])
        except: return None

    async def _ask(self, prompt):
        for _ in range(6):
            try:
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model=self.models[self.m_idx], contents=prompt))
                if res.text: return res.text
            except Exception as e:
                if "429" in str(e): self.k_idx = (self.k_idx + 1) % 3
                else: self.m_idx = (self.m_idx + 1) % 2
                self.client = self._init_client()
        return None

    def _run_qls(self, causal_data, iterations=10000):
        print(f"\n[>>] QLS RUNNING ({iterations} Iterasi): [", end="", flush=True)
        collapse_count = 0
        entities = causal_data.get("entities", [])
        links = causal_data.get("links", [])
        
        for i in range(iterations):
            if i % (iterations // 20) == 0: print("■", end="", flush=True)
            stability = 1.0
            black_swan = random.random() < 0.05
            
            for e in entities:
                vol = float(e.get("volatility", 0.5))
                stability -= (random.uniform(0, vol) * (0.3 if black_swan and vol > 0.6 else 0.15))
            for l in links:
                w = float(l.get("weight", 0))
                if w < 0: stability -= ((random.uniform(0, abs(w)) ** 1.5) * (0.6 if black_swan else 0.3))
                else: stability += (random.uniform(0, w) * 0.1)
                
            if stability < 0.45: collapse_count += 1
                
        print("] DONE\n")
        return (collapse_count / iterations) * 100

    async def predict(self, text):
        p = f"""Ekstrak matriks kausalitas. Tulis "SUBJECT: [Nama]".
        Format Wajib:
        ```json
        {{"entities": [{{"name": "A", "volatility": 0.8}}], "links": [{{"source": "A", "target": "B", "weight": -0.9}}]}}
        ```
        DATA: {text}"""
        
        res = await self._ask(p)
        if not res: return logging.critical("Engine Gagal.")
        
        match = re.search(r'```json\s*(.*?)\s*```', res, re.DOTALL)
        if not match: return logging.critical("Format JSON rusak.")
        
        causal = json.loads(match.group(1))
        subj = re.search(r"SUBJECT:\s*(.*)", res, re.IGNORECASE)
        subj_name = subj.group(1).strip() if subj else "UNKNOWN"
        
        prob = self._run_qls(causal)
        
        clean = re.sub(r'```json.*?```', '', res, flags=re.DOTALL).strip()
        print("\n" + "X"*80 + f"\n[!] PROBABILITAS KEHANCURAN: {prob:.2f}%\n" + "X"*80)
        print(f"{clean}\n" + "="*80)
        
        fp = os.path.join(REPORTS_DIR, f"CHRONOS_{re.sub(r'[^A-Za-z0-9]', '_', subj_name)[:40]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        with open(fp, "w", encoding="utf-8") as f: f.write(f"PROBABILITY: {prob:.2f}%\n\n{clean}")
        print(f"[💾] Proyeksi: {fp}")

if __name__ == "__main__":
    if sys.stdin.isatty():
        os.system('cls' if os.name == 'nt' else 'clear')
        print("[ SATORI ENGINE v3.0 : NON-LINEAR APEX SIMULATOR ]\nMasukkan Skenario (Ketik 'SELESAI' di baris baru):")
        lines = []
        while True:
            line = input()
            if line.strip().upper() == 'SELESAI': break
            lines.append(line)
        if lines: asyncio.run(ChronosSatori().predict("\n".join(lines)))
    else:
        text = sys.stdin.read().replace("SELESAI", "").strip()
        if text: asyncio.run(ChronosSatori().predict(text))