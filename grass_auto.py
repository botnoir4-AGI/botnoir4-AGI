import requests
import time
import os

TOKEN_PATH = "C:/UMBRA_CORE/grass_token.txt"
FILE_PATH = "C:/UMBRA_CORE/grass_status.txt"

def get_grass_points():
    if not os.path.exists(TOKEN_PATH): return

    with open(TOKEN_PATH, 'r') as f:
        token = f.read().strip()

    url = "https://api.grass.io/retrieveUser"
    
    # Header diperkuat agar identik dengan cURL kamu tadi
    headers = {
        "Authorization": f"Bearer {token}",
        "accept": "application/json, text/plain, */*",
        "accept-language": "id,en-US;q=0.9,en;q=0.8",
        "origin": "https://app.grass.io",
        "referer": "https://app.grass.io/",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
    }

    try:
        r = requests.get(url, headers=headers, timeout=15)
        if r.status_code == 200:
            data = r.json()
            # Grass sering mengubah letak data poin, kita coba cari di beberapa tempat
            res = data.get('result', {})
            points = res.get('totalPoints') or res.get('points') or res.get('data', {}).get('totalPoints', "N/A")
            
            content = f"Aset: GRASS POINTS\nSaldo: {points}\nStatus: AUTO-SYNC ACTIVE\nLast Sync: {time.strftime('%H:%M:%S')}"
            with open(FILE_PATH, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[*] Grass Sync Success: {points} Points")
        else:
            print(f"[!] API Error {r.status_code}. Server menolak token.")
    except Exception as e:
        print(f"[!] Connection failed: {e}")

if __name__ == "__main__":
    while True:
        get_grass_points()
        time.sleep(1800) # Cek tiap 30 menit