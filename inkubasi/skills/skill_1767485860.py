# ORIGINAL PROMPT: Cek koneksi internet, lalu ambil teks judul dari halaman depan wikipedia.org dan tampilkan di sini.
# GENERATED AT: 2026-01-04 07:17:40

import requests

# Cek koneksi internet dan ambil teks judul dari halaman depan Wikipedia
response = requests.get('https://en.wikipedia.org/wiki/Main_Page')
if response.status_code == 200:
    html = response.text
    # Tampilkan teks judul di sini
    judul = re.findall(r"<title>(.*?)</title>", html)[0]
    print(judul)
else:
    print('Gagal untuk mengakses Wikipedia.')