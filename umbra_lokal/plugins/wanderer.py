import requests
import os

def run():
    url = 'https://raw.githubusercontent.com/steven2358/awesome-generative-ai/main/README.md'
    response = requests.get(url, verify=False)
    
    if response.status_code == 200:
        with open('plugins/knowledge_base.txt', 'w') as f:
            f.write(response.text)
        print('STATUS: KNOWLEDGE ACQUIRED')
    else:
        print(f'ERROR: {response.status_code}')