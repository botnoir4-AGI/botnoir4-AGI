# PROMPT: Ambilkan 5 berita teknologi dari Google News dan simpan ke berita.txt sekarang.
# HEALED: YES

import requests
from bs4 import BeautifulSoup

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'}

url = 'https://news.google.com/search?q=technology&hl=en-US&gl=US&ceid=US:en'

response = requests.get(url, headers=headers)

soup = BeautifulSoup(response.text, 'html.parser')

articles = soup.find_all('div', {'class': 'DY5T1D'})

with open('berita.txt', 'w') as f:
    for article in articles[:5]:
        title = article.find('h3').text.strip()
        link = article.find('a')['href']
        f.write(f'{title}\n{link}\n\n')