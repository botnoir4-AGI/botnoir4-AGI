import requests
import time

# Data Posisi Kamu
ZEREBRO_CA = "HZ1JovNiHfyvRST3STg4qLpRTUGCsyCgCstnoA7vEt2v"
JUMLAH_TOKEN = 251.18
MODAL_AWAL_USD = 6.00

def check_pnl():
    url = f"https://api.jup.ag/price/v2?ids={ZEREBRO_CA}"
    try:
        response = requests.get(url, timeout=10)
        data = response.json()
        price = float(data['data'][ZEREBRO_CA]['price'])
        
        current_value = price * JUMLAH_TOKEN
        pnl_usd = current_value - MODAL_AWAL_USD
        pnl_percent = (pnl_usd / MODAL_AWAL_USD) * 100
        
        print(f"[{time.strftime('%H:%M:%S')}] --- PnL REPORT ---")
        print(f"Current Value: ${current_value:.2f}")
        print(f"Profit/Loss  : ${pnl_usd:.2f} ({pnl_percent:.2f}%)")
        
        if current_value >= 12.0:
            print(">>> STATUS: TARGET REACHED! SELL 50% NOW! <<<")
            
    except:
        print("Mencari Sinyal Satelit...")

while True:
    check_pnl()
    print("-" * 30)
    time.sleep(30) # Cek tiap 30 detik