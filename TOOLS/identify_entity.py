import socket

def identify_entity(ip):
    try:
        # Coba tarik nama perangkat (Hostname)
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except:
        return "Unknown Entity"

def scan_identity():
    # Kita fokus ke IP yang tadi ngerespon keras (.131) dan sekitarnya
    targets = ["10.124.51.1", "10.124.51.131", "10.124.51.254"]
    
    print("--- UMBRA ENTITY SURVEYOR ---")
    for ip in targets:
        name = identify_entity(ip)
        print(f"[REPORT] IP: {ip} | IDENTITY: {name}")
        
        # Cek Banner Grab (Dengerin apa yang mereka jalanin)
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                # Cek port umum: 80 (Web), 443 (SSL), 22 (SSH)
                for port in [80, 443, 22]:
                    if s.connect_ex((ip, port)) == 0:
                        print(f"    [!] Found Open Port: {port}")
        except:
            pass

if __name__ == "__main__":
    scan_identity()