# UMBRA SKILL: Apa kondisi kamu pagi ini umbra?
# Generated: 2026-04-03 08:38
# Intent: Apa kondisi kamu pagi ini umbra?

import psutil
import datetime
import platform

def get_system_vitals():
    vitals = {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "os": platform.system(),
        "cpu_usage_pct": psutil.cpu_percent(interval=1),
        "ram_usage_pct": psutil.virtual_memory().percent,
        "ram_available_mb": psutil.virtual_memory().available // (1024 * 1024),
        "status": "UMBRA_CORE_READY"
    }
    return vitals

if __name__ == '__main__':
    status = get_system_vitals()
    for key, value in status.items():
        print(f"{key.upper()}: {value}")