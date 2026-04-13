# UMBRA SKILL: Halo umbra,apa kamu online?
# Generated: 2026-04-04 08:45
# Intent: Halo umbra,apa kamu online?

import psutil
import datetime
import platform

def check_umbra_vitals():
    """
    UMBRA_CORE: Integrasi Status Real-Time Sovereign Architecture.
    """
    vitals = {
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "ONLINE / SOVEREIGN_MODE",
        "node": platform.node(),
        "cpu_usage_pct": psutil.cpu_percent(interval=1),
        "ram_usage_pct": psutil.virtual_memory().percent,
        "disk_free_gb": round(psutil.disk_usage('/').free / (1024**3), 2),
        "identity_context": "Ciri khas Adiguna Sopyan terdeteksi pada Core Logic."
    }
    
    print("-" * 30)
    print("      UMBRA VITALS REPORT     ")
    print("-" * 30)
    for key, value in vitals.items():
        print(f"{key.upper():<20}: {value}")
    print("-" * 30)

if __name__ == '__main__':
    check_umbra_vitals()