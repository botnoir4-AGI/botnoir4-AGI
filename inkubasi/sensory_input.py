# C:\UMBRA_CORE\sensory_input.py

import requests
import bs4
import json
import time

class UmbraSensory:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) UmbraCore_ASI_Inkubator/1.0'
        }
        print("[SENSORY] Sensorik Universal Aktif. Memindai Jaringan...")

    def fetch_github_logic(self, query="self-improving-ai"):
        """Mencari pola kode terbaru di GitHub untuk dipelajari."""
        print(f"[SENSORY] Scanning GitHub for: {query}")
        url = f"https://api.github.com/search/repositories?q={query}&sort=stars"
        try:
            r = requests.get(url, headers=self.headers)
            data = r.json()
            # Ambil deskripsi dan README sebagai bahan logika
            return [f"Repo: {item['full_name']} - Desc: {item['description']}" for item in data['items'][:5]]
        except:
            return []

    def fetch_arxiv_seeds(self, query="artificial+super+intelligence"):
        """Mengambil abstrak jurnal ilmiah terbaru tentang AI."""
        print(f"[SENSORY] Scanning ArXiv Scientific Papers...")
        url = f"http://export.arxiv.org/api/query?search_query=all:{query}&start=0&max_results=5"
        try:
            r = requests.get(url)
            soup = bs4.BeautifulSoup(r.content, 'xml')
            entries = soup.find_all('entry')
            return [f"Title: {e.title.text} - Summary: {e.summary.text}" for e in entries]
        except:
            return []

    def collect_all_data(self):
        """Menggabungkan semua input menjadi satu 'makanan' logika."""
        logic_pool = []
        logic_pool.extend(self.fetch_github_logic())
        logic_pool.extend(self.fetch_arxiv_seeds())
        return logic_pool

# Contoh inisialisasi:
# sensor = UmbraSensory()
# data_makan = sensor.collect_all_data()