# PROMPT: Cari berita teknologi terbaru di news.ycombinator.com dan simpan ke hasil_tech.txt
# INTENT: WEB_SCRAPE


import requests
import re
from bs4 import BeautifulSoup

url = "https://news.ycombinator.com"
print(f"[*] Target Locked: {url}")
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}

try:
    response = requests.get(url, headers=headers, timeout=15)
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        # Cari judul berita/artikel
        titles = [t.get_text(strip=True) for t in soup.find_all(['h1', 'h2', 'h3'])]
        print(f"[+] Found {len(titles)} potential elements.")
        
        filename = "hasil_tech.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            count = 0
            for t in titles:
                if len(t) > 10 and count < 20: # Filter teks pendek
                    f.write(t + '\n')
                    print(f"   >> {t[:60]}...")
                    count += 1
        if count > 0:
            print(f"[SUCCESS] Data saved to {filename}")
        else:
            print("[WARN] File created but no valid titles found.")
    else:
        print(f"[!] Access Denied. Status: {response.status_code}")
except Exception as e:
    print(f"[ERROR] Scraping Failed: {e}")
