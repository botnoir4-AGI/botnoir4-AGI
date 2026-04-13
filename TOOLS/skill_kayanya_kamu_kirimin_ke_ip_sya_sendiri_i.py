# UMBRA SKILL: kayanya kamu kirimin ke ip sya sendiri itu kan?
# Generated: 2026-04-02 21:42
# Intent: kayanya kamu kirimin ke ip sya sendiri itu kan?

import socket

def check_local_vitals():
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    print(f"--- NETWORK DIAGNOSTIC ---")
    print(f"System Hostname : {hostname}")
    print(f"Current Local IP: {local_ip}")
    
    target_ip = "192.168.10.50"
    if local_ip == target_ip:
        print(f"STATUS: CONFIRMED. {target_ip} adalah IP unit ini.")
    else:
        print(f"STATUS: EXTERNAL. {target_ip} adalah entitas lain dalam network.")

if __name__ == '__main__':
    check_local_vitals()