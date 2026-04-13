# C:\UMBRA_CORE\inkubasi\umbra_crawler.py
import requests
from bs4 import BeautifulSoup

class UmbraCrawler:
    def __init__(self):
        self.headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

    def fetch_github_trending(self):
        """Mencari repo Python yang sedang trending untuk ide mutasi."""
        url = "https://github.com/trending/python?since=daily"
        try:
            r = requests.get(url, headers=self.headers, timeout=15)
            soup = BeautifulSoup(r.text, 'html.parser')
            repos = soup.select('h2.h3 a')
            return [f"GitHub Repo: {repo.get_text(strip=True)}" for repo in repos[:5]]
        except:
            return []

    def fetch_tech_news(self):
        """Mencari headline teknologi terbaru."""
        url = "https://news.ycombinator.com/"
        try:
            r = requests.get(url, headers=self.headers, timeout=15)
            soup = BeautifulSoup(r.text, 'html.parser')
            titles = soup.select('span.titleline a')
            return [f"Tech News: {t.get_text()}" for t in titles[:5]]
        except:
            return []

    def get_all_intel(self):
        return self.fetch_github_trending() + self.fetch_tech_news()