import requests
import re

def run():
    with open('CLEAN_LIST.txt', 'r') as f:
        clean_list = f.read().splitlines()

    for line in clean_list:
        if 'README.md' in line:
            url = 'https://raw.githubusercontent.com/' + line.split('/')[-1] + '/main/README.md'
            try:
                response = requests.get(url)
                response.raise_for_status()
                text = response.text
                pattern = re.compile(r'(requirements|pip install|api_key|config)')
                matches = pattern.findall(text)
                if matches:
                    with open('EXECUTION_PLAN.txt', 'w') as f:
                        for match in matches:
                            f.write(f'{match}\n')
            except requests.exceptions.RequestException as e:
                print(f'Error: {e}')