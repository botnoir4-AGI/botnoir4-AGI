# PROMPT: Scan port aktif di google.com
# INTENT: NETWORK_SCAN


import socket
import threading
from queue import Queue
import time

target = "google.com"
print(f"[*] Scanning Ports on {target}...")

def port_scan(port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        con = s.connect_ex((target, port))
        if con == 0:
            print(f"[+] PORT {port} IS OPEN")
        s.close()
    except:
        pass

# Daftar port paling umum
common_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 443, 445, 3306, 3389, 8080]

threads = []
for p in common_ports:
    t = threading.Thread(target=port_scan, args=(p,))
    threads.append(t)
    t.start()

for t in threads:
    t.join()
print("[*] Scan Complete.")
