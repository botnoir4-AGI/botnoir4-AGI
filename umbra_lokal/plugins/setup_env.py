import os
import subprocess

def run():
    # Create new folder 'deploy/bot_01'
    if not os.path.exists('deploy'):
        os.makedirs('deploy')
    os.makedirs('deploy/bot_01')

    # Run command 'python -m venv deploy/bot_01/env'
    subprocess.run(['python', '-m', 'venv', 'deploy/bot_01/env'])

    # Create script 'activate.bat' for quick activation
    with open('deploy/bot_01/activate.bat', 'w') as f:
        f.write('@echo off\n')
        f.write('call deploy\\bot_01\\env\\Scripts\\activate\n')

    print("Environment Isolation: SUCCESSFUL")