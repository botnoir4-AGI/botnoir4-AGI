import requests
import time
import os

# --- CONFIGURATION ---
BLACKLIST = [
    'google.com', 'facebook.com', 'twitter.com', 'x.com', 'netflix.com',
    'wikipedia.org', 'youtube.com', 'github.com', 'stackoverflow.com',
    'apple.com', 'microsoft.com', 'linkedin.com', 'zhihu.com', 'naver.com',
    'fmkorea.com', 'opera.com', 'stackexchange.com', 'baidu.com'
]

# Tambahkan daftar kata kunci sensitif yang menandakan kebocoran .env atau shell
VULN_SIGNATURES = [
    "REACT_APP_API_KEY",
    "REACT_APP_SECRET",
    "process.env.",
    "DB_PASSWORD",
    "AWS_ACCESS_KEY_ID",
    "X-React2Shell-Auth: active"
]

def validate_targets():
    print("="*50)
    print(f"[*] [{time.strftime('%H:%M:%S')}] UMBRA VALIDATOR v2.0")
    print(f"[*] Mode: Deep Scrutiny | RAM: 8GB Optimized")
    print("="*50)
    
    try:
        # Membaca file dengan encoding UTF-8 untuk menangani karakter internasional
        with open('POTENTIAL_TARGETS.txt', 'r', encoding='utf-8', errors='ignore') as f:
            raw_targets = list(set(f.read().splitlines()))
    except FileNotFoundError:
        print("[!] Error: POTENTIAL_TARGETS.txt tidak ditemukan.")
        return

    confirmed_vulnerabilities = []
    
    # Filter Blacklist sebelum scanning
    targets = [t for t in raw_targets if not any(domain in t.lower() for domain in BLACKLIST)]
    
    print(f"[*] Raw: {len(raw_targets)} | Filtered: {len(targets)} | Blacklisted: {len(raw_targets)-len(targets)}")
    print("-" * 50)

    for url in targets:
        print(f"[*] Testing: {url}")
        try:
            # Mengirimkan header provokasi untuk memancing respon shell/env
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Umbra-Scanner/2.0',
                'X-React2Shell-Auth': 'ping',
                'Accept': 'text/html,application/xhtml+xml,application/xml'
            }
            
            # Request ke target
            res = requests.get(url, headers=headers, timeout=3, allow_redirects=False)
            
            if res.status_code == 200:
                body = res.text
                found_vuln = False
                
                # Cek apakah ada signature kerentanan di body respons
                for sig in VULN_SIGNATURES:
                    if sig in body:
                        print(f"  [!!!] MATCH FOUND: {sig}")
                        found_vuln = True
                        break
                
                if found_vuln:
                    print(f"  [!] VULNERABLE CONFIRMED: {url}")
                    confirmed_vulnerabilities.append(f"[{time.strftime('%Y-%m-%d %H:%M')}] {url}")
                else:
                    print(f"  [-] Secure (No signatures detected).")
            else:
                print(f"  [-] Status: {res.status_code} (Non-Exploitable)")
                
        except Exception:
            print(f"  [?] Target Unreachable / Timeout.")

    # Simpan hasil final
    if confirmed_vulnerabilities:
        with open('VULNERABLE_CONFIRMED.txt', 'a', encoding='utf-8') as f_out:
            f_out.write("\n".join(confirmed_vulnerabilities) + "\n")
        print("="*50)
        print(f"[FINALITY] {len(confirmed_vulnerabilities)} Targets Secured in VULNERABLE_CONFIRMED.txt")
    else:
        print("="*50)
        print("[-] No active vulnerabilities confirmed in this batch.")

if __name__ == "__main__":
    validate_targets()