# UMBRA SKILL: selamat pagi umbra. apa kondisi kamu hari ini?
# Generated: 2026-04-03 06:56
# Intent: selamat pagi umbra. apa kondisi kamu hari ini?

import psutil
import datetime
import os

def check_umbra_vitals():
    print(f"--- UMBRA SYSTEM VITAL REPORT | {datetime.datetime.now()} ---")
    
    # CPU Health
    cpu_usage = psutil.cpu_percent(interval=1)
    cpu_cores = psutil.cpu_count()
    
    # RAM Health
    memory = psutil.virtual_memory()
    ram_used = memory.used / (1024 ** 2)
    ram_total = memory.total / (1024 ** 2)
    ram_percent = memory.percent
    
    # Storage Health
    disk = psutil.disk_usage('C:')
    disk_free = disk.free / (1024 ** 3)
    
    print(f"CPU Status: {cpu_usage}% usage across {cpu_cores} cores.")
    print(f"RAM Status: {ram_used:.2f}MB / {ram_total:.2f}MB ({ram_percent}%)")
    print(f"Disk Status (C:): {disk_free:.2f} GB free.")
    print(f"Integrity: CryoCore Logic Overclocked.")
    print("--- END REPORT ---")

if __name__ == "__main__":
    check_umbra_vitals()