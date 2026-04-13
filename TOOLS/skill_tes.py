# UMBRA SKILL: tes
# Generated: 2026-04-02 19:07
# Intent: tes

import psutil
import socket

def verify_system_connectivity():
    # Diagnostic Network Test
    target = "8.8.8.8"
    port = 53
    timeout = 3
    
    print(f"--- UMBRA CONNECTIVITY TEST ---")
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((target, port))
        status = "CONNECTED"
    except Exception as e:
        status = f"DISCONNECTED: {e}"
        
    # Vital Check integration
    ram = psutil.virtual_memory()
    
    print(f"Network Status: {status}")
    print(f"RAM Utilization: {ram.percent}%")
    
    if ram.percent > 70:
        print("ACTION: Suggesting 'ram_purge.py' execution to stabilize Sovereign-01.")
    
    print("-------------------------------")

if __name__ == '__main__':
    verify_system_connectivity()