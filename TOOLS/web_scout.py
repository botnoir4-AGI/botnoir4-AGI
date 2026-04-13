import sys
import requests
from bs4 import BeautifulSoup

def scrape_intelligence(url):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    try:
        res = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(res.text, 'html.parser')
        
        # Ambil Judul & Semua Headline (h1-h4) + Paragraf
        title = soup.title.string if soup.title else "No Title"
        # Cari semua elemen teks penting
        elements = soup.find_all(['h1', 'h2', 'h3', 'h4', 'p'])
        
        content_list = []
        for el in elements:
            txt = el.get_text().strip()
            if len(txt) > 20: content_list.append(f"- {txt}")
            
        print(f"TITLE: {title}")
        print("-" * 30)
        print("\n".join(content_list[:20])) # Ambil 20 baris teratas
        print("-" * 30)
        print(f"STATUS: INTELLIGENCE GATHERED FROM {url}")
        
    except Exception as e:
        print(f"FAILURE: {e}")

if __name__ == "__main__":
    if len(sys.argv) > 1: scrape_intelligence(sys.argv[1])