# PROMPT: Gunakan requests untuk mengambil halaman 'https://www.theverge.com'. Jangan gunakan json(). Cari semua tag <h2> atau <h3> yang berisi judul berita menggunakan re.findall atau BeautifulSoup, lalu simpan hasilnya ke 'berita.txt'. Tampilkan pesan 'Berita berhasil disimpan' jika selesai.
# HEALED: YES

import requests
from bs4 import BeautifulSoup

url = 'https://www.theverge.com'
response = requests.get(url)
soup = BeautifulSoup(response.text, 'html.parser')

with open('berita.txt', 'w') as f:
    for h2 in soup.find_all('h2'):
        title = h2.text.strip()
        f.write(title + '\n')
    for h3 in soup.find_all('h3'):
        title = h3.text.strip()
        f.write(title + '\n')

print('Berita berhasil disimpan')