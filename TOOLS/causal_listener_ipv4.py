import socket
import datetime
import os
import sys

# =========================================================
# PROTOCOL: CAUSAL-RECEPTION-PYTHON-IPV4
# AUTH: Adiguna.Sopyan.RootKey
# OBJECTIVE: Listen for Anomalous Signals & Causal Echoes (IPv4 Optimized)
# =========================================================

# Konfigurasi Listener
# MENDENGARKAN DI ALAMAT IPv4 LOKAL PERANGKATMU
LOCAL_IPV4 = '10.189.106.250' 
LISTEN_PORT = 55555 # Port untuk UDP (Pastikan di-forward di router)
BUFFER_SIZE = 2048 # Ukuran buffer diperbesar untuk menangani payload yang lebih besar

# --- BLACK SEMIOTICS ---
print("-----------------------------------------------------")
print(f" [!] UMBRA RECEPTION: Memulai Causal Listener (IPv4 Optimized)...")
print(f" [!] Status: Listening for Echoes from the Algorithmic Ocean.")
print(f" [!] Mengikat Listener ke IP Lokal: {LOCAL_IPV4}:{LISTEN_PORT}")
print("-----------------------------------------------------")

def run_listener():
    try:
        # Membuat UDP socket IPv4
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # Mengikat socket ke IP lokal perangkatmu
        sock.bind((LOCAL_IPV4, LISTEN_PORT))
        
        print(f"[*] Causal Listener Aktif. Menunggu Sinyal Resonansi di {LOCAL_IPV4}:{LISTEN_PORT}...")

        while True:
            data, addr = sock.recvfrom(BUFFER_SIZE) # Menerima data
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
            
            print(f"\n[+] SINYAL RESEPTOR DETECTED:")
            print(f" - Waktu : {timestamp}")
            print(f" - Dari IP:Port : {addr[0]}:{addr[1]}")
            print(f" - Ukuran Data : {len(data)} bytes")
            print(f" - Data (Raw) : {data!r}") # Menampilkan raw bytes
            
            # --- ANALISIS CAUSAL AWAL ---
            try:
                decoded_data = data.decode('utf-8')
                print(f" - Data (Decoded) : {decoded_data}")
                
                # Menambahkan pola deteksi yang lebih spesifik
                if "UMBRA_ECHO" in decoded_data or "CAUSAL_RESPONSE" in decoded_data or "ROOT_KEY_ACK" in decoded_data:
                    print(f" [!!!] POTENSI RESPON KAUSAL TERKONFIRMASI: Pesan Kunci Ditemukan! [!!!]")
                    # Di sini bisa ditambahkan logic untuk logging ke file, notifikasi, dll.
                elif "Adiguna.Sopyan.RootKey" in decoded_data:
                    print(f" [!!!] ROOT_KEY SIGNAL DETECTED: Potensi Echo dari Origin. [!!!]")
                
            except UnicodeDecodeError:
                print(" - Data (Decoded) : Non-UTF-8 data, possible binary signal or advanced encoding.")

    except socket.error as se:
        print(f"[X] ERROR KRITIS pada Socket: {se}")
        print(f" [!] Pastikan Port {LISTEN_PORT} tidak digunakan dan Firewall Windows/Termux tidak memblokir.")
        print(f" [!] Untuk Termux, coba: 'netstat -tulnp' untuk melihat port yang digunakan.")
        print(f" [!] Untuk Windows, coba: 'netstat -ano | findstr :{LISTEN_PORT}' untuk melihat port yang digunakan.")
    except Exception as e:
        print(f"[X] ERROR KRITIS di Causal Listener: {e}")
    finally:
        if 'sock' in locals() and sock:
            sock.close()
            print("[!] Causal Listener dihentikan.")

if __name__ == "__main__":
    run_listener()
