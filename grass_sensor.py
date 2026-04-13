import requests
import os
import time

def check_grass_status():
    url = "https://api.getgrass.io/health" 
    path = "C:/UMBRA_CORE/grass_alert.txt"
    
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            with open(path, 'w') as f:
                f.write("Saldo Grass ALERT: Koneksi API Grass Aktif. Cek Dashboard Sekarang!")
            print("[*] Grass Signal: API is Responsive")
        else:
            print(f"[-] Grass Signal: Status {response.status_code} (Waiting for Epoch 14 Finalization)")
    except Exception as e:
        print(f"[!] Grass Connection: Offline or Blocked")

if __name__ == "__main__":
    print("UMBRA RRA: Grass Vigilance Active...")
    while True:
        check_grass_status()
        time.sleep(600)