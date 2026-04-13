# UMBRA SKILL: tapi script tadi masih simulasi kan? belum real?
# Generated: 2026-04-02 21:44
# Intent: tapi script tadi masih simulasi kan? belum real?

import socket

def verify_network_identity():
    target_ip = "192.168.10.50"
    try:
        # Mengambil hostname unit NUC lokal
        hostname = socket.gethostname()
        # Mengambil daftar semua IP yang terikat pada interface aktif
        local_ips = socket.gethostbyname_ex(hostname)[2]
        
        print(f"--- UMBRA NETWORK VERIFICATION ---")
        print(f"System Hostname : {hostname}")
        print(f"Detected Local IPs: {local_ips}")
        print(f"Targeting IP    : {target_ip}")
        
        if target_ip in local_ips:
            status = "MATCH: Target IP adalah LOCAL INTERFACE unit ini."
        elif target_ip == "127.0.0.1":
            status = "MATCH: Target IP adalah LOOPBACK."
        else:
            status = "MISMATCH: Target IP adalah ENTITAS EKSTERNAL di jaringan LAN."
            
        print(f"VERDICT: {status}")
        
    except Exception as e:
        print(f"ERROR: Gagal mengakses network stack: {e}")

if __name__ == '__main__':
    verify_network_identity()