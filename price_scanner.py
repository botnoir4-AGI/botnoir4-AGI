import requests
import os
import time
from datetime import datetime

# --- CONFIG ---
FILE_PATH = "C:/UMBRA_CORE/solana_price.txt"

def fetch_sol_price():
    url = "https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd"
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            price = r.json()['solana']['usd']
            now = datetime.now().strftime("%H:%M:%S | %d/%m/%Y")
            content = f"Aset: SOL\nHarga: {price} USD\nTime: {now}\nStatus: Monitoring Active."
            
            with open(FILE_PATH, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[*] Price Updated: {price} USD")
    except: print("[!] Error fetching price.")

if __name__ == "__main__":
    while True:
        fetch_sol_price()
        time.sleep(300) # Cek tiap 5 menit (standar efisiensi)