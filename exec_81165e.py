import os
import subprocess

def terminate_python_processes():
    try:
        if os.name == 'nt':
            cmd = "taskkill /F /IM python.exe /T"
        else:
            cmd = "pkill -9 python"
        subprocess.run(cmd, shell=True, check=True)
        print("SUCCESS: All Python processes terminated.")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == '__main__':
    terminate_python_processes()