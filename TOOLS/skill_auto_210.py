# auto_210
import subprocess
import json
import os
import uuid
from datetime import datetime

class UMBRA_StorageSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "storage_integrity_v1.json")
        self.canary_dir = r"C:\UMBRA_CORE\CANARY"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        if not os.path.exists(self.canary_dir):
            os.makedirs(self.canary_dir)

    def audit_vss(self):
        print(f"[STORAGE_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # 1. Audit Volume Shadow Copy Service (VSS) - Target utama ransomware
        try:
            cmd = "vssadmin list shadows"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            findings["vss_active"] = "Contents of shadow copy set" in res.stdout
            findings["shadow_count"] = res.stdout.count("Shadow Copy ID:")
        except:
            findings["vss_active"] = "ERROR"

        return findings

    def check_canary_integrity(self):
        # 2. Implementasi Canary Files (File umpan untuk deteksi enkripsi dini)
        canary_files = [os.path.join(self.canary_dir, f"000_core_manifest_{i}.sys") for i in range(3)]
        anomalies = []
        
        for cf in canary_files:
            if not os.path.exists(cf):
                # Buat file jika belum ada
                with open(cf, "w") as f:
                    f.write(str(uuid.uuid4()) * 100)
            else:
                # Cek apakah file bisa dibaca (tidak dikunci/dienkripsi)
                try:
                    with open(cf, "r") as f:
                        f.read(10)
                except:
                    anomalies.append(f"CANARY_ACCESS_DENIED: {cf}")
        
        return anomalies

    def execute_audit(self):
        vss_data = self.audit_vss()
        canary_anomalies = self.check_canary_integrity()
        
        # Logika Kasualitas: Shadow Copies dihapus + Canary tidak bisa dibaca = Ransomware Aktif
        status = "STABLE"
        anomalies = []

        if vss_data.get("shadow_count", 0) == 0:
            status = "CAUTION"
            anomalies.append("NO_VSS_BACKUPS: Shadow copies are missing or deleted.")

        if canary_anomalies:
            status = "CRITICAL"
            anomalies.extend(canary_anomalies)

        report = {
            "cycle": 210,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "vss_status": vss_data,
            "anomalies": anomalies,
            "meta": "VSS & Ransomware Canary Integrity Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Storage Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Shadow copies terdeteksi dan Canary Integrity utuh.")

        print(f"[AUDIT_COMPLETE] Report cached: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_StorageSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 210 Selesai. Kedaulatan data fisik diverifikasi.")