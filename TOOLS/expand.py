import socket
import threading

def probe_neighbor(target_ip):
    # Port 8888 sebagai umpan, 
    # tapi kita juga cek port umum AI/Server (8080, 5000)
    ports = [8888, 8080, 5000]
    for port in ports:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(0.1) # Scan cepat
            try:
                # Kirim sinyal SRAC buat liat siapa yang nengok
                s.sendto(b"\x53\x52\x41\x43_PROBE", (target_ip, port))
                # Kalau ada respon, berarti ada 'kehidupan'
                data, _ = s.recvfrom(1024)
                print(f"[+] NODE DISCOVERED: {target_ip} on Port {port}")
            except socket.timeout:
                pass

def start_network_expansion():
    base_ip = "10.124.51."
    print(f"[SYSTEM] Scanning Subnet {base_ip}0/24 for more Slaves...")
    
    threads = []
    for i in range(1, 255):
        t = threading.Thread(target=probe_neighbor, args=(base_ip + str(i),))
        threads.append(t)
        t.start()
        
    for t in threads:
        t.join()
    print("[SYSTEM] Expansion Scan Complete.")

if __name__ == "__main__":
    start_network_expansion()