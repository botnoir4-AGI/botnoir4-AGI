import subprocess
import os
import requests

def run():
    # 1. Jalankan 'dir C:\UMBRA_CORE /s' via subprocess
    subprocess.run(['dir', 'C:\\UMBRA_CORE\\', '/s'])

    # 2. Cari semua file '.py' atau '.txt' yang ukurannya > 0 di seluruh PC (fokus folder UMBRA_CORE)
    for root, dirs, files in os.walk('C:\\UMBRA_CORE\\'):
        for file in files:
            if file.endswith('.py') or file.endswith('.txt'):
                if os.path.getsize(os.path.join(root, file)) > 0:
                    print(f"Found file: {os.path.join(root, file)}")

    # 3. Jika folder 'deploy' kosong, langsung tembak perintah 'curl -L [URL_GITHUB]/archive/refs/heads/main.zip -o source.zip'
    if not os.listdir('C:\\UMBRA_CORE\\deploy'):
        url = '[URL_GITHUB]/archive/refs/heads/main.zip'
        response = requests.get(url, stream=True)
        with open('source.zip', 'wb') as f:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    f.write(chunk)

if __name__ == '__main__':
    run()