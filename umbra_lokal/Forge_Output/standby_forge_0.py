import requests

# Get current USD-RUPIAH exchange rate from API
try:
    response = requests.get('https://api.exchangerate-api.com/v4/latest/USD')
    data = response.json()
except requests.exceptions.RequestException as e:
    print(f"Error: {e}")
    usd_rupiah_rate = None  # Set the rate to None if an error occurs
else:
    usd_rupiah_rate = data['rates']['RUP']

if usd_rupiah_rate is not None:
    print(f"Harga USD hari ini: 1 USD = {usd_rupiah_rate:.2f} RUP")
else:
    print("Error occurred. Unable to retrieve exchange rate.")