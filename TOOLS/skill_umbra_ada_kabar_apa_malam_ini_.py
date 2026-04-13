# UMBRA SKILL: umbra ada kabar apa malam ini?
# Generated: 2026-04-03 23:26
# Intent: umbra ada kabar apa malam ini?

import platform
import psutil
import datetime

def check_system_vitals():
    vitals = {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "os": platform.system(),
        "processor": platform.processor(),
        "cpu_usage_pct": psutil.cpu_percent(interval=1),
        "memory_usage_pct": psutil.virtual_memory().percent,
        "disk_free_gb": psutil.disk_usage('/').free // (2**30)
    }
    
    print(f"--- UMBRA CORE DIAGNOSTICS ---")
    for key, value in vitals.items():
        print(f"{key.upper()}: {value}")
    print(f"STATUS: SYSTEM_READY_FOR_COMMAND")

if __name__ == '__main__':
    check_system_vitals()