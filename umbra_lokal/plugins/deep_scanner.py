import requests
from pathlib import Path

def run():
    # 1. Kosongkan 'RESEARCH_NOTES.txt' (mode 'w')
    with open('RESEARCH_NOTES.txt', 'w', encoding='utf-8') as f:
        pass

    # 2. Ambil URL GitHub dari 'plugins/knowledge_base.txt'
    with open('plugins/knowledge_base.txt', 'r') as f:
        url = f.read().strip()

    # 3. Coba akses '[URL]/raw/main/README.md'
    try:
        response = requests.get(f'{url}/raw/main/README.md')
        if response.status_code == 404:
            # 4. Jika responnya 'Not Found' atau eror, langsung coba '[URL]/raw/master/README.md'
            response = requests.get(f'{url}/raw/master/README.md')
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return

    # 5. Jika dapet, tulis link-nya + 300 karakter pertama ke 'RESEARCH_NOTES.txt' (UTF-8)
    if response.status_code == 200:
        with open('RESEARCH_NOTES.txt', 'a', encoding='utf-8') as f:
            f.write(f'{url}/raw/main/README.md\n{response.text[:300]}\n')

    # Print: 'SYSTEM: REAL DATA ANCHORED'
    print('SYSTEM: REAL DATA ANCHORED')