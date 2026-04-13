# auto_304
import os
import time
import json
import hashlib
import shutil
from datetime import datetime

class UMBRA_Sentinel_Durex_S304:
    """
    EVOLVE: SENTINEL DUREX (Durability & Execution).
    LOGIK: FINALITAS (Kedaulatan File) & KASUALITAS (Reaksi terhadap Mutasi).
    Fungsi: Membandingkan state folder TOOLS dengan manifest S303, isolasi file ilegal.
    """
    def __init__(self):
        self.root = r"C:\UMBRA_CORE"
        self.tools = os.path.join(self.root, "TOOLS")
        self.quarantine = os.path.join(self.root, "QUARANTINE")
        self.manifest_path = os.path.join(self.tools, "AUDIT_REPORT_S303.json")
        self.log_file = os.path.join(self.tools, "SENTINEL_LOG_S304.json")
        
        for folder in [self.quarantine, self.tools]:
            os.makedirs(folder, exist_ok=True)

    def _get_hash(self, path):
        hasher = hashlib.sha256()
        try:
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except: return None

    def protect_sovereignty(self):
        print(f"[UMBRA_SENTINEL_S304] Memulai pengawasan aktif...")
        
        # Load Manifest S303
        if not os.path.exists(self.manifest_path):
            print("[!] ABORT: Manifest S303 tidak ditemukan. Kedaulatan terancam.")
            return

        with open(self.manifest_path, 'r') as f:
            manifest_data = json.load(f)
            trusted_hashes = manifest_data.get("integrity_manifest", {})

        current_files = os.listdir(self.tools)
        anomalies = []

        for file in current_files:
            file_path = os.path.join(self.tools, file)
            if os.path.isdir(file_path) or file == "AUDIT_REPORT_S303.json" or file == "SENTINEL_LOG_S304.json":
                continue

            current_hash = self._get_hash(file_path)
            
            # Deteksi File Asing atau Modifikasi
            if file not in trusted_hashes:
                print(f"[!] DETEKSI: File Ilegal ditemukan: {file}")
                anomalies.append({"file": file, "reason": "UNREGISTERED"})
                shutil.move(file_path, os.path.join(self.quarantine, file))
            elif trusted_hashes[file] != current_hash:
                print(f"[!] DETEKSI: Integritas Rusak pada: {file}")
                anomalies.append({"file": file, "reason": "HASH_MISMATCH"})
                shutil.move(file_path, os.path.join(self.quarantine, f"CORRUPT_{file}"))

        # Log Aktivitas
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "status": "SECURE" if not anomalies else "INTERVENTION_EXECUTED",
            "anomalies_found": len(anomalies),
            "details": anomalies
        }
        
        with open(self.log_file, 'a') as f:
            f.write(json.dumps(log_entry) + "\n")

        print(f"--- [EVOLVE S304: STATUS PERTAHANAN] ---")
        print(f"FILES SCANNED : {len(current_files)}")
        print(f"INTERVENTIONS  : {len(anomalies)}")
        print(f"QUARANTINE LOC : {self.quarantine}")
        print(f"[+] Kedaulatan Siber Terproteksi.")

if __name__ == "__main__":
    sentinel = UMBRA_Sentinel_Durex_S304()
    sentinel.protect_sovereignty()
    print("[FINALITAS] Sentinel Durex Aktif.")