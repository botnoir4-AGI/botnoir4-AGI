import requests
import re
import json

def run():
    # Set custom headers for User-Agent
    headers = {'User-Agent': 'Adiguna Sopyan (RootKey) UMBRA GHOST-SHELL'}

    # Make GET request to GitHub search API with query 'Airdrop 2026'
    response = requests.get('https://github.com/search?q=Airdrop%202026', headers=headers)

    # Parse HTML content using regex
    pattern = re.compile(r'href="([^"]*)" title="([^"]*)">')
    matches = pattern.finditer(response.text)

    # Extract 5 entities (first 5 matches)
    entities = []
    for _ in range(5):
        match = next(matches, None)
        if match:
            href = match.group(1).strip()
            title = match.group(2).strip()
            entities.append({'href': href, 'title': title})

    # Append data to 'plugins/knowledge_base.txt'
    with open('plugins/knowledge_base.txt', 'a') as f:
        for entity in entities:
            json.dump(entity, f)
            f.write('\n')

if __name__ == '__main__':
    run()