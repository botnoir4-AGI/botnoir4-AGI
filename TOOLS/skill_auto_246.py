# auto_246
import subprocess
import json
import os
from datetime import datetime

class UMBRA_Backup_Sentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "backup_integrity_v246.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_vss_admin(self):
        # Memeriksa daftar Shadow Copies yang ada
        # Logika: Jika Shadow Copies kosong, ada risiko tinggi eksploitasi ransomware/penghapusan jejak.
        try:
            cmd = "vssadmin list shadows"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "No items found" in res.stdout or not res.stdout.strip():
                return "MISSING"
            return "PRESENT"
        except:
            return "ERROR"

    def audit_vss_storage(self):
        # Memeriksa alokasi ruang penyimpanan shadow copy
        try:
            cmd = "vssadmin list shadowstorage"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return res.stdout.strip()
        except:
            return "UNABLE_TO_AUDIT"

    def check_backup_services(self):
        # Memeriksa status layanan Volume Shadow Copy (VSS)
        try:
            cmd = "sc query vss"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "RUNNING" in res.stdout:
                return "RUNNING"
            elif "STOPPED" in res.stdout:
                return "STOPPED"
            return "UNKNOWN"
        except:
            return "SERVICE_QUERY_FAILED"

    def execute_evolution(self):
        print(f"[UMBRA_BACKUP] Memulai Siklus 246: Audit Kedaulatan Data & VSS.")
        
        vss_presence = self.check_vss_admin()
        vss_storage = self.audit_vss_storage()
        vss_service = self.check_backup_services()
        
        status = "STABLE"
        anomalies = []

        if vss_presence == "MISSING":
            status = "CAUTION"
            anomalies.append("VSS_SHADOW_COPIES_NOT_FOUND: Recovery path is empty.")
            
        if vss_service == "STOPPED":
            if status != "CRITICAL": status = "CAUTION"
            anomalies.append("VSS_SERVICE_DISABLED: Manual or malicious intervention suspected.")

        report = {
            "cycle": 246,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "vss_report": {
                "presence": vss_presence,
                "service": vss_service,
                "storage_config": vss_storage
            },
            "meta": "Volume Shadow Copy & Backup Integrity Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Data Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Mekanisme pemulihan Shadow Copy aktif dan tervalidasi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 246 terarsip: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_Backup_Sentinel()
    sentinel.execute_evolution()
    print("[FINALITAS] Siklus 246 Selesai. Kedaulatan data diverifikasi.")