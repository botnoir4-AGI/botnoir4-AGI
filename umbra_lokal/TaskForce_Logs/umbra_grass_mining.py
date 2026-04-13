import time
import requests
import json
from loguru import logger
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# --- KONFIGURASI OPERASIONAL ---
TELEGRAM_TOKEN = '8479457648:AAEk63SfZJmgQrqQCnTfoLzs9vo4zO3Ax8U'
CHAT_ID = '5851515623'
GOOGLE_PROXY = 'https://script.google.com/macros/s/AKfycbz0nH_Dm-6U8mQfpqGrYaHH9LnnyEyyLcoBN73GK9tR6ZK_PLMdvliyP2M8SUNfjHQi/exec'

# --- UPDATE POIN ANDA DI SINI ---
GRASS_POIN_ANDA =  30000
DAWN_POIN_ANDA = 13820   

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0 Safari/537.36'}

def get_indodax_price(symbol):
    try:
        pair = symbol.replace('/', '').lower()
        url = f"https://indodax.com/api/ticker/{pair}"
        res = requests.get(url, headers=HEADERS, timeout=10, verify=False).json()
        return float(res['ticker']['last'])
    except: return None

def get_global_price(symbol):
    try:
        clean_symbol = symbol.replace('/', '')
        target_api = f"https://api.bybit.com/v5/market/tickers?category=spot&symbol={clean_symbol}"
        proxy_url = f"{GOOGLE_PROXY}?url={target_api}"
        response = requests.get(proxy_url, headers=HEADERS, timeout=15)
        data = json.loads(response.text.strip())
        return float(data['result']['list'][0]['lastPrice'])
    except: return None

def get_grass_price():
    try:
        url = f"{GOOGLE_PROXY}?url=https://api.bybit.com/v5/market/tickers?category=spot&symbol=GRASSUSDT"
        response = requests.get(url, timeout=10)
        data = json.loads(response.text.strip())
        return float(data['result']['list'][0]['lastPrice'])
    except: return 1.12

targets = [('BTC/USDT', 'BTC/IDR'), ('ETH/USDT', 'ETH/IDR'), ('SOL/USDT', 'SOL/IDR')]

logger.info("--- NODE-01: UMBRA DUAL-NODE ENGINE ---")
logger.info(f"STATUS: Grass [{GRASS_POIN_ANDA}] | DAWN [{DAWN_POIN_ANDA}]")

while True:
    try:
        usdt_idr = get_indodax_price('USDT/IDR')
        grass_usd = get_grass_price()
        
        if usdt_idr and grass_usd:
            # 1. Hitung Grass (Estimasi 1000 Pts = 1.5 Token)
            est_grass_token = (GRASS_POIN_ANDA / 1000) * 1.5
            val_grass_rp = est_grass_token * grass_usd * usdt_idr
            
            # 2. Hitung DAWN (Estimasi Konservatif $0.0003 per Poin)
            # Catatan: DAWN belum listing, ini adalah angka spekulatif pasar pre-market
            val_dawn_rp = DAWN_POIN_ANDA * 0.0003 * usdt_idr * 10 # Multiplier spekulasi
            
            total_gabungan = val_grass_rp + val_dawn_rp
            
            logger.success(f"💰 Total Est: Rp{total_gabungan:,.0f} | GRASS: ${grass_usd} | Kurs: Rp{usdt_idr:,.0f}")
            logger.debug(f"Breakdown: Grass Rp{val_grass_rp:,.0f} | DAWN Rp{val_dawn_rp:,.0f}")

            # CEK GAP PASAR
            for g_sym, t_sym in targets:
                global_p = get_global_price(g_sym)
                local_p = get_indodax_price(t_sym)
                if global_p and local_p:
                    gap = ((local_p - (global_p * usdt_idr)) / (global_p * usdt_idr)) * 100
                    if abs(gap) > 0.18:
                        logger.warning(f"🚀 GAP ALERT! {t_sym}: {gap:.2f}%")
        
    except Exception as e:
        logger.error(f"Sync Error: {e}")
            
    time.sleep(20)