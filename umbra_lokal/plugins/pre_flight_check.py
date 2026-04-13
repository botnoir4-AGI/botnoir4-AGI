import os
import re

def run():
    root_dir = 'deploy/bot_01/source'
    pattern = r'.*\.example$|.*config.*'

    for dirpath, dirnames, filenames in os.walk(root_dir):
        for filename in filenames:
            if re.match(pattern, filename):
                file_path = os.path.join(dirpath, filename)
                with open(file_path, 'r') as f:
                    content = f.read()
                    params = re.findall(r'API_KEY|WALLET_ADDRESS', content)
                    print(f"File: {file_path}")
                    if params:
                        print("Parameter(s) to be filled:")
                        for param in params:
                            print(param)

if __name__ == '__main__':
    run()