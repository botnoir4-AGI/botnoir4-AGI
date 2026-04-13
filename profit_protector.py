import requests
import time

# --- CONFIG ---
TOKEN_ADDRESS = "ALAMAT_TOKEN_YG_DIBELI"
BUY_PRICE = 0.00001 # Ganti dengan harga saat kamu beli
TARGET_PROFIT = 1.20 # 20% Profit

def check_exit():
    url = f"https://api.dexscreener.com/latest/dex/tokens/{TOKEN_ADDRESS}"
    try:
        r = requests.get(url, timeout=15)
        if r.status_code == 200:
            pair = r.json().get('pairs', [{}])[0]
            current_price = float(pair.get('priceUsd', 0))
            
            profit = current_price / BUY_PRICE
            if profit >= TARGET_PROFIT:
                msg = f"🔥 TARGET REACHED!\nToken: {TOKEN_ADDRESS[:6]}\nProfit: {((profit-1)*100):.2f}%\nJUAL SEKARANG DI JUPITER!"
                with open("C:/UMBRA_CORE/trade_exit.txt", "w") as f:
                    f.write(msg)
                return True
        return False
    except: return False

if __name__ == "__main__":
    print("[*] Profit Protector Active...")
    while True:
        if check_exit(): break # Berhenti jika sudah lapor
        time.sleep(60)