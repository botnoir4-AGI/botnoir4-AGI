import requests
import time

ZEREBRO_CA = "HZ1JovNiHfyvRST3STg4qLpRTUGCsyCgCstnoA7vEt2v"

def monitor_pool():
    # Jalur Alternatif: GeckoTerminal (Biasanya lebih 'los' buat ISP Indo)
    url = f"https://api.geckoterminal.com/api/v2/networks/solana/tokens/{ZEREBRO_CA}"
    headers = {'Accept': 'application/json'}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()
        
        # Ekstrak data dari struktur Gecko yang beda
        attr = data['data']['attributes']
        price = attr['price_usd']
        liq = attr['total_reserve_in_usd'] # Ini isi kolamnya
        
        print(f"[{time.strftime('%H:%M:%S')}] RADAR CLEAR (GECKO PATH)!")
        print(f"Harga ZEREBRO: ${price}")
        print(f"Isi Kolam (Reserve): ${float(liq):,.2f}")
    except:
        print("ISP Masih Rewel... Mencoba Jalur Alternatif Terakhir...")

while True:
    monitor_pool()
    print("-" * 30)
    time.sleep(15)