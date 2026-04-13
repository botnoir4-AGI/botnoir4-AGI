# PROMPT: Ambil berita utama dari situs berita teknologi hari ini dan simpan ke file berita.txt.
# HEALED: YES

import json

import requests

# Simpan headline ke file berita.txt
with open('berita.txt', 'w') as f:
    try:
        response = requests.get('https://www.cnn.com/')
        if response.status_code == 200:
            headlines = response.json()
            for headline in headlines:
                f.write(headline + '\n')
        else:
            print(f'Gagal memuat data. Status code: {response.status_code}')
    except Exception as e:
        print(f'Gagal menavigasi situs web. Error: {e}')