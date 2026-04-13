"""
UMBRA TOOL: auto_evolve_scheduler
Generated: 2026-04-08T00:35:07.990570
Source: Autonomous Evolution
"""
import sys, os
sys.path.append(r'C:\UMBRA_CORE')

import os
import sys
import subprocess

def auto_evolve_scheduler():
    task_name = "UMBRA_AutoEvolve"
    script_path = os.path.abspath("umbra.py")
    python_exe = sys.executable
    
    # Perintah XML-style untuk schtasks memerlukan durasi dalam format menit/jam
    # Pengaturan /sc hourly /mo 1 menjalankan script setiap 1 jam
    command = [
        'schtasks', '/create', 
        '/tn', task_name, 
        '/tr', f'"{python_exe}" "{script_path}"', 
        '/sc', 'hourly', 
        '/mo', '1', 
        '/f'
    ]
    
    try:
        if not os.path.exists(script_path):
            print(f"FAILED: Script {script_path} tidak ditemukan.")
            return

        result = subprocess.run(command, capture_output=True, text=True, check=True)
        print(f"SUCCESS: Task '{task_name}' berhasil didaftarkan. Siklus: 1 Jam. Output: {result.stdout.strip()}")
    except subprocess.CalledProcessError as e:
        print(f"FAILED: Gagal mendaftarkan task ke Windows Task Scheduler. Error: {e.stderr.strip()}")
    except Exception as e:
        print(f"ERROR: Terjadi kesalahan sistem: {str(e)}")

if __name__ == "__main__":
    auto_evolve_scheduler()