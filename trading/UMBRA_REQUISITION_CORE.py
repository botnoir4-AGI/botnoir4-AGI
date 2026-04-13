import requests, json, time, re, logging
from datetime import datetime

# --- FINALITY SURVIVAL MODE ---
BRAIN_GATEWAY = "http://localhost:8001/v1/chat/completions"

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(message)s')
logger = logging.getLogger("UMBRA_FREE_CLAIM")

class SurvivalEngine:
    async def find_free_claims(self):
        """Memaksa Gemini mencari celah klaim tanpa modal."""
        prompt = (
            "Cari link klaim airdrop Solana, faucet, atau free-mint NFT yang aktif detik ini. "
            "Fokus pada yang tidak butuh biaya gas besar (di bawah 0.001 SOL). "
            "Berikan URL langsung."
        )
        try:
            r = requests.post(BRAIN_GATEWAY, json={"prompt": prompt}, timeout=60)
            res = r.json()['choices'][0]['message']['content']
            logger.info(f"!! [INFO] Hasil Scan Survival: {res} !!")
        except: pass

if __name__ == "__main__":
    # Jalankan ini setiap 5 menit sekali agar tidak membuang resource
    engine = SurvivalEngine()
    import asyncio
    asyncio.run(engine.find_free_claims())