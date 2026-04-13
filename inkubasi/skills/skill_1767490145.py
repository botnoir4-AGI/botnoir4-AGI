# INTENT: WEB_SCRAPE

import requests
from bs4 import BeautifulSoup
url = "Cari berita di \'https://google.com\' tentang politik apa saja. Simpan hasilnya di \'tes.txt\'."
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
print(f"[*] Extracting from {url}...")
try:
    res = requests.get(url, headers=headers, timeout=15)
    soup = BeautifulSoup(res.text, 'html.parser')
    results = []
    # Ambil Text dari Link yang panjang (Judul Berita)
    for link in soup.find_all('a'):
        text = link.get_text(strip=True)
        if len(text) > 30 and "comment" not in text.lower():
            results.append(text)
    # Fallback ke H1-H3
    if len(results) < 3:
        for h in soup.find_all(['h1', 'h2', 'h3']):
            results.append(h.get_text(strip=True))
    
    filename = "out.1.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        unique = list(set(results))
        for r in unique[:20]:
            f.write(r + '\n')
            print(f"   >> {r[:50]}...")
    print(f"[SUCCESS] Saved {len(unique[:20])} items.")
except Exception as e: print(f"[ERROR] {e}")
