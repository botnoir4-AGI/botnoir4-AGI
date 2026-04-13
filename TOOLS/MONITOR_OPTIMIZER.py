import os
import psutil
import datetime

def run_optimization():
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    ram_usage = psutil.virtual_memory().percent
    
    print(f"[{timestamp}] OPTIMIZING... Current RAM: {ram_usage}%")
    
    # Logic: Jika RAM > 80%, simulasi clear cache / trigger garbage collection
    if ram_usage > 80:
        print("[ALERT] RAM High. Implementing emergency cache purge.")
    else:
        print("[OK] System within safe parameters.")

if __name__ == '__main__':
    run_optimization()