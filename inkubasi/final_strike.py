import socket
import sys
import threading
from datetime import datetime

TARGET_IP = "10.136.139.203"
# Port yang umum untuk pintu masuk (Web, SSH, RDP, SMB, DB)
COMMON_PORTS = [21, 22, 23, 25, 53, 80, 110, 135, 139, 443, 445, 1433, 3306, 3389, 5000, 8080]

def get_banner(sock):
    """Mencoba mengambil informasi identitas dari port yang terbuka."""
    try:
        sock.send(b'Hello\r\n')
        return sock.recv(1024).decode().strip()
    except:
        return "No banner detected"

def scan_port(ip, port):
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1.5)
        result = sock.connect_ex((ip, port))
        
        if result == 0:
            print(f"[!] PORT {port} OPEN")
            banner = get_banner(sock)
            if banner:
                print(f"    |_ Banner: {banner}")
        sock.close()
    except Exception as e:
        pass

def start_recon():
    print("-" * 50)
    print(f"UMBRA RECONNAISSANCE STARTING ON: {TARGET_IP}")
    print(f"TIME: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)

    threads = []
    for port in COMMON_PORTS:
        t = threading.Thread(target=scan_port, args=(TARGET_IP, port))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()

    print("-" * 50)
    print("RECON COMPLETE. ANALYZE THE RESULTS ABOVE.")
    print("-" * 50)

if __name__ == "__main__":
    start_recon()