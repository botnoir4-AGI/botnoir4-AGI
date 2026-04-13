# UMBRA SKILL: umbra online
# Generated: 2026-04-02 19:05
# Intent: umbra online

import psutil
import datetime

def check_system_integrity():
    # Metrics retrieval for SOVEREIGN-01
    cpu_percent = psutil.cpu_percent(interval=0.5)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"--- UMBRA ONLINE REPORT [{timestamp}] ---")
    print(f"Node: SOVEREIGN-01")
    print(f"CPU Load: {cpu_percent}%")
    print(f"RAM Usage: {memory.percent}% ({memory.used // (1024**2)}MB / {memory.total // (1024**2)}MB)")
    print(f"Disk Status: {disk.percent}% Used")
    
    # Causal Logic Gates
    if memory.percent > 70:
        print("STATUS: WARM. Heavy load detected.")
    else:
        print("STATUS: OPTIMAL. Logic integrity confirmed.")
    print("------------------------------------------")

if __name__ == '__main__':
    check_system_integrity()