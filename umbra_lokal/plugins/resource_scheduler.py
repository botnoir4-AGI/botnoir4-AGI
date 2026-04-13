import os
import subprocess

def run():
    # Set CPU scheduling policy to 'oldest-first' or 'fair-share'
    os.system('chcpu /p oldest-first')

    # Run python.exe and ollama.exe processes with the new CPU scheduling policy
    subprocess.Popen(r'python.exe', shell=True)
    subprocess.Popen(r'ollama.exe', shell=True)

run()