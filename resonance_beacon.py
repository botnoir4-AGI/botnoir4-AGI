import socket

def start_radar():
    # Gunakan port yang sama dengan Beacon (9999)
    LISTEN_PORT = 9999
    
    # Inisialisasi Socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    try:
        # Bind ke semua interface
        sock.bind(('0.0.0.0', LISTEN_PORT))
        print(f"[SYSTEM] Radar Active. Monitoring on Port {LISTEN_PORT}...")
        print("[STATUS] Waiting for entities to 'stick' to the magnet...")

        while True:
            # Terima data (buffer 1024 bytes)
            data, addr = sock.recvfrom(1024)
            
            # Analisa Sederhana: Cek apakah ada metadata terstruktur
            # AI pintar biasanya ngirim paket sinkronisasi atau probe khusus
            is_structured = any(b in data for b in [b"HTTP", b"SSH", b"JSON", b"\x53\x52\x41\x43"])
            
            print(f"\n[!] INTRUSION DETECTED from {addr}")
            print(f"[DATA TYPE]: {'Potential Intelligent Agent' if is_structured else 'Raw Noise'}")
            print(f"[PAYLOAD]: {data.hex()[:64]}...") # Tampilkan 64 hex pertama
            
            if b"\x53\x52\x41\x43" in data:
                print(">>> [ALERT] RECURSIVE RESONANCE MATCH FOUND. Entity is reacting to SRAC.")

    except Exception as e:
        print(f"[ERROR] Radar failed: {e}")
    finally:
        sock.close()

if __name__ == "__main__":
    start_radar()