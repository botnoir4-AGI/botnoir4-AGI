# PROMPT: Tampilkan alamat IP publik saya saat ini dengan mengakses 'https://api.ipify.org'. Pastikan gunakan 'import requests' dan tampilkan hasilnya dengan jelas.
# HEALED: YES

import requests

try:
    response = requests.get('https://api.ipify.org')
    ip_address = response.text
except requests.exceptions.RequestException as e:
    print(f'Error: {e}')
else:
    print(f'The public IP address is: {ip_address}')