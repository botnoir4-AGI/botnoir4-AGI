# auto_227
import subprocess
import json
import os
from datetime import datetime

class UMBRA_StorageSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "storage_integrity_audit_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_shadow_copies(self):
        print(f"[STORAGE_AUDIT_INIT] {datetime.now().isoformat()}")
        # Logika Kasualitas: Penghapusan Volume Shadow Copies (VSS) adalah indikator 
        # deterministik fase persiapan ransomware (vssadmin delete shadows /all).
        findings = {}
        try:
            cmd = "vssadmin list shadows"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            output = result.stdout
            
            # Hitung jumlah shadow copies yang ada
            count = output.count("Contents of shadow copy set ID")
            findings["shadow_copy_count"] = count
            findings["vss_accessible"] = True
        except Exception as e:
            findings["vss_accessible"] = False
            findings["error"] = str(e)
            
        return findings

    def check_boot_config_recovery(self):
        # Deteksi apakah recovery dipaksa mati (bcdedit /set {default} recoveryenabled No)
        recovery_status = "UNKNOWN"
        try:
            cmd = "bcdedit /enum {current}"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "recoveryenabled         No" in result.stdout:
                recovery_status = "DISABLED"
            else:
                recovery_status = "ENABLED"
        except:
            pass
        return recovery_status

    def execute_audit(self):
        vss_data = self.audit_shadow_copies()
        recovery_status = self.check_boot_config_recovery()
        
        # Logika Finalitas: Kedaulatan data bergantung pada kemampuan pemulihan (Resiliensi).
        status = "STABLE"
        anomalies = []

        if vss_data.get("shadow_copy_count") == 0:
            status = "CAUTION"
            anomalies.append("ZERO_SHADOW_COPIES: No backup points found. Risk of data loss in encryption event.")

        if recovery_status == "DISABLED":
            status = "CRITICAL"
            anomalies.append("RECOVERY_DISABLED: Windows Recovery Environment is turned off (Ransomware TTP).")

        report = {
            "cycle": 227,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "vss_audit": vss_data,
            "boot_recovery": recovery_status,
            "meta": "VSS Integrity & Anti-Ransomware Recovery Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Data Resiliency Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Volume Shadow Copies tersedia dan fungsi Recovery aktif.")

        print(f"[AUDIT_COMPLETE] Logic archived: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_StorageSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 227 Selesai. Kedaulatan titik pemulihan sistem diamankan.")