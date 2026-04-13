import time
import random
from duckduckgo_search import DDGS

DORKS = [
    '":3000" + "React App"',      # Port 3000 adalah default React development
    '":8080" + "React App"',      # Port 8080 sering dipakai untuk proxy/auth
    'intitle:"React App" "manifest.json"', 
    'inurl:".env" "REACT_APP"',   # Mencari file env langsung
    '"index of" "node_modules"'   # Mencari direktori modul yang terbuka
]

def ghost_recon():
    print(f"[*] [{time.strftime('%H:%M:%S')}] GHOST RECON: Initiating DuckDuckGo Stealth Scan...")
    targets_found = 0
    
    with DDGS() as ddgs:
        for dork in DORKS:
            print(f"[*] Probing Dork: {dork}")
            try:
                # Mengambil hasil dari DuckDuckGo
                results = ddgs.text(dork, max_results=15)
                for r in results:
                    url = r['href']
                    with open('POTENTIAL_TARGETS.txt', 'a', encoding='utf-8') as f:
                        f.write(f"{url}\n")
                    targets_found += 1
                    print(f"  [+] secured: {url}")
                
                # Delay kecil agar tidak dianggap spam
                time.sleep(random.uniform(3, 7))
                
            except Exception as e:
                print(f"  [!] Skip: {e}")
                continue

    print(f"\n[FINAL] {targets_found} Targets secured in POTENTIAL_TARGETS.txt")

if __name__ == "__main__":
    ghost_recon()