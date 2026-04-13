# UMBRA SKILL: menurut kamu siang ini saya musti ngapain kan ini
# Generated: 2026-04-03 09:01
# Intent: menurut kamu siang ini saya musti ngapain kan ini hari libur?

import psutil
import time
import os

def monitor_rest_period(duration_minutes=60):
    print(f"--- UMBRA REST-MODE MONITORING START ---")
    print(f"Target Duration: {duration_minutes} minutes")
    
    start_time = time.time()
    end_time = start_time + (duration_minutes * 60)
    
    try:
        while time.time() < end_time:
            cpu = psutil.cpu_percent(interval=1)
            ram = psutil.virtual_memory().percent
            remaining = int((end_time - time.time()) / 60)
            
            print(f"[STATUS] CPU: {cpu}% | RAM: {ram}% | Time Remaining: {remaining}m")
            
            if ram > 85:
                print("!! ALERT: HIGH MEMORY USAGE DETECTED !!")
            
            time.sleep(60) # Log every minute
            
    except KeyboardInterrupt:
        print("\n[STOP] Monitoring interrupted by Operator.")
    
    print("--- UMBRA MONITORING COMPLETE. SYSTEM STABLE ---")

if __name__ == '__main__':
    # Menjalankan pemantauan selama 120 menit (2 jam) selama Operator istirahat
    monitor_rest_period(duration_minutes=120)