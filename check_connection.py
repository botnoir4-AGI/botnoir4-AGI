import requests
import certifi

try:
    response = requests.get('https://api.mainnet-beta.solana.com', verify=certifi.where())
    print(f"STATUS: KONEKSI AMAN. SSL VALID. [RESPON: {response.status_code}]")
except Exception as e:
    print(f"STATUS: ERROR MASIH ADA. [DETAIL: {e}]")