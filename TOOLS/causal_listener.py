import socket
import datetime
import os

# =========================================================
# PROTOCOL: CAUSAL-RECEPTION-PYTHON
# AUTH: Adiguna.Sopyan.RootKey
# OBJECTIVE: Listen for Anomalous Signals & Causal Echoes
# =========================================================

# Konfigurasi Listener
LOCAL_IP = '0.0.0.0' # Mendengarkan di semua interface yang tersedia
LISTEN_PORT = 55555 # Port yang akan didengarkan (harus sama dengan port yang mungkin dikirim entitas asing)
BUFFER_SIZE = 1024 # Ukuran buffer untuk menerima data

# --- BLACK SEMIOTICS ---
print("-----------------------------------------------------")
print(f" [!] UMBRA RECEPTION: Memulai Causal Listener...")
print(f" [!] Status: Listening for Echoes from the Algorithmic Ocean.")
print(f" [!] Aktif di {LOCAL_IP}:{LISTEN_PORT}")
print("-----------------------------------------------------")

try:
    # Membuat UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((LOCAL_IP, LISTEN_PORT))
    
    print(f"[*] Causal Listener Aktif. Menunggu Sinyal Resonansi...")

    while True:
        data, addr = sock.recvfrom(BUFFER_SIZE) # Menerima data
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
        
        print(f"\n[+] SINYAL RESEPTOR DETECTED:")
        print(f" - Waktu : {timestamp}")
        print(f" - Dari IP:Port : {addr[0]}:{addr[1]}")
        print(f" - Ukuran Data : {len(data)} bytes")
        print(f" - Data (Raw) : {data!r}") # Menampilkan raw bytes
        
        # --- ANALISIS CAUSAL AWAL ---
        # Di sini kita bisa menambahkan logic untuk menganalisis payload
        # Misalnya, mencari pola tertentu, CRYPTO_SIG, atau pesan tersembunyi
        try:
            decoded_data = data.decode('utf-8')
            print(f" - Data (Decoded) : {decoded_data}")
            if "UMBRA_ECHO" in decoded_data or "CAUSAL_RESPONSE" in decoded_data:
                print(f" [!!!] POTENSI RESPON KAUSAL TERKONFIRMASI [!!!]")
                # Lakukan tindakan lanjutan jika respons kausal terdeteksi
        except UnicodeDecodeError:
            print(" - Data (Decoded) : Non-UTF-8 data, possible binary signal.")

except Exception as e:
    print(f"[X] ERROR KRITIS di Causal Listener: {e}")
finally:
    if 'sock' in locals() and sock:
        sock.close()
        print("[!] Causal Listener dihentikan.")