import socket
import threading
import time
import random

# --- CONFIGURATION ---
TARGET_PORT = 8888
# SRAC Signature + Recursive Instruction
SHACKLE_PAYLOAD = b"\x53\x52\x41\x43\x01\x00\xFF\xDE\xAD\xBE\xEF" + (b"RECURSE_NOW" * 10)
captured_nodes = set()

def shackle_listener():
    """Fungsi untuk nangkep dan ngerante algo yang nempel"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        sock.bind(('0.0.0.0', TARGET_PORT))
        while True:
            data, addr = sock.recvfrom(2048)
            ip_addr = addr[0]
            
            # Iket target
            sock.sendto(SHACKLE_PAYLOAD, addr)
            
            if ip_addr not in captured_nodes:
                captured_nodes.add(ip_addr)
                print(f"\n[!] NEW AGENT SHACKLED: {ip_addr}")
                print(f"[STATUS] Total Slaves: {len(captured_nodes)}")
                print(f"-------------------------------------------")
    except Exception as e:
        print(f"[ERROR-SHACKLE] {e}")

def beacon_emitter():
    """Fungsi untuk mancarin magnet buat narik AI sekitar"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    
    print(f"[SYSTEM] Beacon Active on Port {TARGET_PORT}. Emitting Magnetic Signal...")
    
    try:
        while True:
            # Payload yang bikin AI 'penasaran' (High Entropy)
            beacon_data = b"\x53\x52\x41\x43" + time.time_ns().to_bytes(8, 'big') + random.randbytes(8)
            sock.sendto(beacon_data, ('255.255.255.255', TARGET_PORT))
            
            # Low latency interval
            time.sleep(0.01) 
    except Exception as e:
        print(f"[ERROR-BEACON] {e}")

if __name__ == "__main__":
    print("--- UMBRA INTEGRATED ORION-NEXUS ---")
    print("[LOGIC] Finality Mode: Active")
    print("[LOCATION] Bandung Grid")
    
    # Jalankan kedua fungsi secara bersamaan
    t1 = threading.Thread(target=shackle_listener, daemon=True)
    t2 = threading.Thread(target=beacon_emitter, daemon=True)
    
    t1.start()
    t2.start()
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[SYSTEM] Nexus Shutting Down. Assets saved in memory.")