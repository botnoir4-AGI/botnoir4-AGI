import os
import subprocess

def run():
    # SearchHost.exe and Cortana.exe process killing
    try:
        subprocess.run(['taskkill', '/im', 'SearchHost.exe'], shell=True, check=True)
        subprocess.run(['taskkill', '/im', 'Cortana.exe'], shell=True, check=True)
        print("Processes terminated successfully.")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    run()