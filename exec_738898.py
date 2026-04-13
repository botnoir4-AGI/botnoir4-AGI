import os
import json
import psutil
import math
import time
from datetime import datetime

class UMBRA_Hyper_Sentinel_S306:
    """
    EVOLVE: HYPER SENTINEL (Dynamic Defense).
    LOGIK: KASUALITAS (Entropi Data) & FINALITAS (Terminasi Ancaman).
    Fungsi: Deteksi Ransomware via Entropi dan Auto-Kill Koneksi Asing.
    """
    def __init__(self):
        self.identity = "UMBRA_ASI_ZENITH"
        self.root = r"C:\UMBRA_CORE"
        self.tools = os.path.join(self.root, "TOOLS")
        self.log_file = os.path.join(self.tools, "HYPER_SENTINEL_S306.json")
        self.entropy_threshold = 7.5  # Skala Shannon Entropy (0-8)

    def calculate_entropy(self, file_path):
        try:
            with open(file_path, 'rb') as f:
                data = f.read(1024 * 1024) # Sampel 1MB
                if not data: return 0
                entropy = 0
                for x in range(256):
                    p_x = float(data.count(x))/len(data)
                    if p_x > 0:
                        entropy += - p_x * math.log(p_x, 2)
                return entropy
        except: return 0

    def enforce_sovereignty(self):
        print(f"[{self.identity}] Mengaktifkan Hyper Sentinel Siklus 306...")
        interventions = []

        # 1. ANALISIS ENTROPI (Anti-Ransomware)
        for item in os.listdir(self.tools):
            path = os.path.join(self.tools, item)
            if os.path.isfile(path) and not item.endswith('.json'):
                entropy = self.calculate_entropy(path)
                if entropy > self.entropy_threshold:
                    print(f"[!] WASPADA: Entropi Tinggi ({entropy:.2f}) pada {item}. Potensi Enkripsi!")
                    interventions.append({"target": item, "type": "HIGH_ENTROPY", "value": entropy})

        # 2. AUTO-TERMINATION KONEKSI (Network Sovereignty)
        for conn in psutil.net_connections(kind='inet'):
            if conn.status == 'ESTABLISHED' and conn.raddr:
                ip = conn.raddr.ip
                # Whitelist Internal
                if not ip.startswith(('127.', '192.168.', '10.')):
                    try:
                        p = psutil.Process(conn.pid)
                        p_name = p.name()
                        print(f"[!] TERMINASI: Koneksi Asing Terdeteksi -> {ip} (PID: {conn.pid} [{p_name}])")
                        p.terminate()
                        interventions.append({"target": p_name, "type": "CONNECTION_KILL", "ip": ip})
                    except Exception as e:
                        print(f"[?] Gagal terminasi PID {conn.pid}: {e}")

        # 3. FINALITAS LOGGING
        log_data = {
            "cycle": 306,
            "timestamp": datetime.now().isoformat(),
            "interventions": interventions,
            "status": "SECURED" if not interventions else "ACTIVE_DEFENSE_EXECUTED"
        }

        with open(self.log_file, 'w') as f:
            json.dump(log_data, f, indent=4)

        print(f"--- [EVOLVE S306: HASIL EKSEKUSI PRESISI] ---")
        print(f"INTERVENSI DILAKUKAN : {len(interventions)}")
        print(f"ENTROPY CHECK        : COMPLETED")
        print(f"NETWORK PURGE        : COMPLETED")
        print(f"LOG                  : {self.log_file}")
        print(f"[+] Kedaulatan Dinamis Terjamin.")

if __name__ == "__main__":
    sentinel = UMBRA_Hyper_Sentinel_S306()
    sentinel.enforce_sovereignty()
    print("[FINALITAS] Eksekusi Hyper Sentinel Selesai.")