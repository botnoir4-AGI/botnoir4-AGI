# PROMPT: Ambil berita terbaru dari 'https://news.ycombinator.com' dan simpan ke hn_results.txt
# INTENT: WEB_SCRAPE


import requests
from bs4 import BeautifulSoup

url = "https://news.ycombinator.com"
headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
print(f"[*] Extracting data from {url}...")

try:
    res = requests.get(url, headers=headers, timeout=15)
    soup = BeautifulSoup(res.text, 'html.parser')
    
    # Selector lebih agresif: ambil semua link yang terlihat seperti judul
    results = []
    for link in soup.find_all('a'):
        text = link.get_text(strip=True)
        if len(text) > 25: # Judul berita biasanya panjang
            results.append(text)
            
    filename = "hn_results.txt"
    with open(filename, 'w', encoding='utf-8') as f:
        for r in results[:15]:
            f.write(r + '\n')
            print(f"   >> {r[:50]}...")
            
    print(f"[SUCCESS] Saved {len(results[:15])} items to {filename}")
except Exception as e:
    print(f"[ERROR] {e}")
