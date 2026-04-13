import requests
import os

def download_file(url, filename):
    folder = "C:/UMBRA_CORE"
    path = os.path.join(folder, filename)
    print(f"Fetching from: {url}...")
    
    response = requests.get(url)
    if response.status_code == 200:
        with open(path, 'wb') as f:
            f.write(response.content)
        print(f"SUCCESS: {filename} has been secured in {folder}")
    else:
        print(f"ERROR: Failed to fetch. Status code: {response.status_code}")

if __name__ == "__main__":
    target_url = input("Masukkan URL file: ")
    target_name = input("Simpan dengan nama (misal: bot.py): ")
    download_file(target_url, target_name)