import requests
import re
import set

def run():
    headers = {'User-Agent': 'Mozilla/5.0'}
    response = requests.get('https://github.com/search?q=Airdrop+2026&type=repositories', headers=headers)
    
    html = response.text
    repo_names = re.findall(r'href="/([^/]+/[^/]+)"', html)
    
    unique_repo_names = set(set(set(repo_names)))
    full_repo_names = ['https://github.com/' + name for name in unique_repo_names]
    
    with open('plugins/knowledge_base.txt', 'a') as f:
        for repo_name in full_repo_names:
            f.write(repo_name + '\n')
    
    print(f'SYSTEM: {len(full_repo_names)} INTEL LINKS SECURED')

run()