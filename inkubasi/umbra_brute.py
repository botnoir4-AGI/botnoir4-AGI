import socket
import requests
import threading
import time

# --- TARGET RANGE (Contoh Range IP Provider Lokal / Cloud) ---
# Kita gunakan range IP acak yang sering dipakai VPS/Server development
IP_PREFIX = "103.150.190." # Ini hanya contoh, bisa diganti range lain

TARGET_PORT = 3000  # Pintu masuk utama React2Shell
TIMEOUT = 2

def scan_ip(ip):
    try:
        # 1. Cek apakah Port 3000 Terbuka
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(TIMEOUT)
            if s.connect_ex((ip, TARGET_PORT)) == 0:
                print(f"[+] FOUND OPEN PORT: {ip}:{TARGET_PORT}")
                
                # 2. Jika terbuka, cek apakah itu React App yang bocor
                url = f"http://ip:{TARGET_PORT}"
                try:
                    res = requests.get(url, timeout=3)
                    if "react" in res.text.lower() or res.status_code == 200:
                        print(f"  [!!!] HIT: {ip} is a LIVE REACT SERVER")
                        with open("LOOT_CANDIDATES.txt", "a") as f:
                            f.write(f"{ip}:{TARGET_PORT}\n")
                except:
                    pass
    except:
        pass

def brute_force_scan():
    print(f"[*] [{time.strftime('%H:%M:%S')}] UMBRA BRUTE: Scanning Range {IP_PREFIX}0-255")
    threads = []
    for i in range(1, 255):
        ip = IP_PREFIX + str(i)
        t = threading.Thread(target=scan_ip, args=(ip,))
        threads.append(t)
        t.start()
        
        # Jaga agar NUC 8GB tidak meledak (max 20 thread sekaligus)
        if len(threads) >= 20:
            for thread in threads:
                thread.join()
            threads = []

if __name__ == "__main__":
    brute_force_scan()