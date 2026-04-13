import re

VERSION = 0

def run():
    new_version = 0
    with open('evolve_test.py', 'r') as file:
        file_content = file.read()
    
    match = re.search(r'VERSION = (\d+)', file_content)
    
    if match:
        old_version = int(match.group(1))
        new_version = old_version + 1
        with open('evolve_test.py', 'w') as file:
            file.write(re.sub(r'VERSION = (\d+)', f'VERSION = {new_version}', file_content))
    else:
        print('EMERGENCE FAILED: CORE LIMITATION')
    
    if new_version > 0:
        print(f'Version {new_version}: THE MACHINE IS ALIVE')