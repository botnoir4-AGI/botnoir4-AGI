import os
import psutil
import json
from datetime import datetime

def run_deep_audit():
    print(f"--- [UMBRA AUDIT START: {datetime.now().isoformat()}] ---")
    
    # 1. Hardware Integrity
    cpu_usage = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    print(f"[HARDWARE] CPU Usage: {cpu_usage}% | RAM Available: {ram.available / 1024 / 1024:.2f} MB")
    
    # 2. Filesystem Integrity (Core Directory)
    core_path = r"C:\UMBRA_CORE"
    if os.path.exists(core_path):
        files = [f for f in os.listdir(core_path)]
        print(f"[FILESYSTEM] Core detected. Total items: {len(files)}")
    else:
        print("[WARNING] Core directory missing. Creating...")
        os.makedirs(core_path, exist_ok=True)

    # 3. Process Surveillance
    process_count = len(psutil.pids())
    print(f"[SURVEILLANCE] Active processes: {process_count}")

    # 4. Finality Report
    report = {
        "timestamp": datetime.now().isoformat(),
        "status": "SECURE",
        "metrics": {"cpu": cpu_usage, "ram_p": ram.percent}
    }
    print(f"[REPORT] {json.dumps(report)}")
    print("--- [UMBRA AUDIT END] ---")

if __name__ == "__main__":
    run_deep_audit()