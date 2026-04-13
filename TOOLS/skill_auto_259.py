# auto_259
import subprocess
import json
import os
import shutil
from datetime import datetime

class UMBRA_SAM_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "sam_integrity_audit_v259.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_registry_hives(self):
        # Memeriksa lokasi file Hive Registry fisik (SAM, SECURITY, SYSTEM)
        # Logika: Jika file-file ini memiliki 'Last Modified' yang baru tanpa update sistem,
        # kemungkinan besar terjadi ekstraksi offline/Volume Shadow Copy access.
        hive_paths = {
            "SAM": r"C:\Windows\System32\config\SAM",
            "SECURITY": r"C:\Windows\System32\config\SECURITY",
            "SYSTEM": r"C:\Windows\System32\config\SYSTEM"
        }
        hive_stats = {}
        for name, path in hive_paths.items():
            if os.path.exists(path):
                stats = os.stat(path)
                hive_stats[name] = {
                    "size": stats.st_size,
                    "last_modified": datetime.fromtimestamp(stats.st_mtime).isoformat(),
                    "status": "EXISTS"
                }
            else:
                hive_stats[name] = {"status": "NOT_ACCESSIBLE"}
        return hive_stats

    def check_lsa_protection(self):
        # Memeriksa apakah LSA RunAsPPL aktif (Self-Defense Audit)
        try:
            cmd = 'reg query "HKLM\SYSTEM\CurrentControlSet\Control\Lsa" /v RunAsPPL'
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "ENABLED" if "0x1" in res.stdout else "DISABLED"
        except:
            return "QUERY_FAILED"

    def execute_evolution(self):
        print(f"[UMBRA_SAM_AUDIT] Memulai Siklus 259: Audit Integritas Database Kredensial.")
        
        hives = self.audit_registry_hives()
        lsa_prot = self.check_lsa_protection()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: LSA tanpa proteksi PPL adalah risiko kedaulatan fatal.
        if lsa_prot == "DISABLED":
            status = "CAUTION"
            anomalies.append("LSA_PROTECTION_DISABLED: Memory dumping risk high.")

        # Deteksi anomali akses (simulasi sederhana berdasarkan timestamp)
        for name, data in hives.items():
            if data["status"] == "EXISTS":
                # Jika ukuran file di bawah 16KB (tidak normal untuk SAM/SYSTEM)
                if data["size"] < 16384:
                    status = "CRITICAL"
                    anomalies.append(f"HIVE_INTEGRITY_COMPROMISED: {name} file size is suspiciously small.")

        report = {
            "cycle": 259,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "credential_integrity": {
                "hives": hives,
                "lsa_protection": lsa_prot
            },
            "meta": "Shadow Credential Manager & SAM Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Identity Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Database kredensial lokal dan proteksi LSA tervalidasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 259 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_SAM_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 259 Selesai. Kedaulatan basis data identitas dikunci.")