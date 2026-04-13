import os, sys, asyncio, logging, re, json, requests
from datetime import datetime
from bs4 import BeautifulSoup
from ddgs import DDGS
from google import genai

REPORTS_DIR = r"C:\UMBRA_CORE\REPORTS\QUANTUS_RESONANCE"
os.makedirs(REPORTS_DIR, exist_ok=True)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class MarketOsint:
    def hunt_market(self, ticker):
        logging.info(f"[*] Scanning Market Sentiment for: {ticker}")
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(f"{ticker} stock market sentiment anomaly news", max_results=3))
                return "\n".join([r['body'] for r in results])
        except: return "Data pasar tidak terjangkau."

class QuantusResonance:
    def __init__(self):
        self.api_keys = ["AIzaSyB0BHOVswPgsbULT32dv9Paaj2tSBDJ4hA", "AIzaSyBN2XdBrtNOtlYfnhnHFyAgrPCo_iT0GsQ", "AIzaSyD3v01USLZ-s_a5MO8id7PNe0jEs0GwLj0"]
        self.current_key = 0
        self.client = self._init_client()
        self.osint = MarketOsint()

    def _init_client(self):
        try: return genai.Client(api_key=self.api_keys[self.current_key])
        except Exception: return None

    async def analyze_autonomous(self, ticker):
        print(f"\n[>>] PHASE 1: PHANTOM MARKET SCAN ({ticker})...")
        market_data = self.osint.hunt_market(ticker)
        
        print("[>>] PHASE 2: CALCULATING RESONANCE...")
        p = f"""Lakukan Market Resonance Audit.
        TICKER: {ticker}
        DATA SENTIMEN TERBARU: {market_data}
        
        OUTPUT:
        1. LIQUIDITY RISK: (Low/High)
        2. ANOMALY DETECTION: Adakah tanda manipulasi?
        3. VERDICT: Arbitrase Likuiditas (0-100%)."""
        
        for _ in range(4): # Mekanisme ketahanan 429
            try:
                res = await asyncio.to_thread(lambda: self.client.models.generate_content(model="gemini-2.5-flash", contents=p))
                if res.text:
                    print("\n" + "X"*80 + f"\n{res.text}\n" + "X"*80)
                    fp = os.path.join(REPORTS_DIR, f"QUANTUS_{re.sub(r'[^A-Za-z0-9]', '_', ticker)[:20]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
                    with open(fp, "w", encoding="utf-8") as f: f.write(res.text)
                    return True
            except Exception as e:
                if "429" in str(e):
                    self.current_key = (self.current_key + 1) % len(self.api_keys)
                    self.client = self._init_client()
        return False
    
if __name__ == "__main__":
    if sys.stdin.isatty():
        t = input("[>] MASUKKAN TICKER/PERUSAHAAN: ").strip()
        if t: asyncio.run(QuantusResonance().analyze_autonomous(t))
    else:
        t = sys.stdin.read().strip()
        if t: asyncio.run(QuantusResonance().analyze_autonomous(t))