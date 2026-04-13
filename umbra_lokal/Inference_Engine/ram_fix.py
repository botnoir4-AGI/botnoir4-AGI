import psutil
import os

def clean_ram():
    print("--- UMBRA EMERGENCY RAM PURGE ---")
    current_pid = os.getpid()
    for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
        try:
            # JANGAN matikan proses vital
            vital = ['python.exe', 'ollama', 'explorer.exe', 'cmd.exe', 'powershell.exe']
            if proc.info['name'].lower() not in vital and proc.pid != current_pid:
                if proc.info['memory_percent'] > 1.0: # Jika makan RAM > 1%
                    print(f"Terminating non-vital: {proc.info['name']} (PID: {proc.pid})")
                    proc.terminate()
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    print("Purge complete.")

if __name__ == "__main__":
    clean_ram()