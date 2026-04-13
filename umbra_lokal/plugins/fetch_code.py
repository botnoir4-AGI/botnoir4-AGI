import re
import subprocess
import requests
import os
import zipfile

def run():
    with open('RESEARCH_NOTES.txt', 'r', encoding='utf-8', errors='ignore') as f:
        notes = f.read()

    url_pattern = re.compile(r'https://github\.com/[a-zA-Z0-9\-_.]+/[a-zA-Z0-9\-_.]+')
    url_match = url_pattern.search(notes)
    
    if url_match:
        url = url_match.group()
        try:
            subprocess.run(['git', 'clone', url, 'deploy/bot_01/source'])
        except FileNotFoundError:
            response = requests.get(f'{url}/archive/refs/heads/main.zip')
            response.raise_for_status()
            with open('main.zip', 'wb') as f:
                f.write(response.content)
            with zipfile.ZipFile('main.zip', 'r') as zip_ref:
                zip_ref.extractall('.')
    else:
        print("No URL found in the notes.")

    print("Code Landed.")