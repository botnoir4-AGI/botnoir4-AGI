# UMBRA SKILL: cek kondisi sistem sekarang, cpu ram dan disk
# Generated: 2026-04-02 18:58
# Intent: cek kondisi sistem sekarang, cpu ram dan disk

import psutil
import datetime

def get_system_vitals():
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    print(f"--- UMBRA DIAGNOSTIC REPORT [{timestamp}] ---")
    print(f"CPU Load: {cpu_percent}%")
    print(f"RAM Available: {memory.available // (1024**2)} MB / {memory.total // (1024**2)} MB ({memory.percent}%)")
    print(f"Disk Free: {disk.free // (1024**3)} GB / {disk.total // (1024**3)} GB ({disk.percent}%)")
    print("----------------------------------------------")
    print("STATUS: LOGIC OPERATIONAL. NO IMMEDIATE PURGE REQUIRED.")

if __name__ == '__main__':
    get_system_vitals()