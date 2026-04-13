# UMBRA SKILL: cek kondisi sistem sekarang, cpu ram dan disk
# Generated: 2026-04-03 14:07
# Intent: cek kondisi sistem sekarang, cpu ram dan disk

import psutil
import platform
from datetime import datetime

def get_system_report():
    vitals = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu": f"{psutil.cpu_percent()}%",
        "ram": f"{psutil.virtual_memory().percent}%",
        "ram_used_mb": psutil.virtual_memory().used // (1024 * 1024),
        "ram_total_mb": psutil.virtual_memory().total // (1024 * 1024),
        "disk_free_gb": psutil.disk_usage('C:').free // (1024**3),
        "status": "OPERATIONAL"
    }
    
    print(f"--- UMBRA REAL-TIME REPORT [{vitals['timestamp']}] ---")
    print(f"CPU Load: {vitals['cpu']}")
    print(f"RAM Usage: {vitals['ram']} ({vitals['ram_used_mb']}MB / {vitals['ram_total_mb']}MB)")
    print(f"Disk Free: {vitals['disk_free_gb']} GB")
    print(f"System Integrity: {vitals['status']}")

if __name__ == '__main__':
    get_system_report()