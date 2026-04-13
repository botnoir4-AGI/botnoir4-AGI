# auto_296
import os
import json
import subprocess
from datetime import datetime

class UMBRA_VSS_Sovereignty_Guardian:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "vss_integrity_audit_v296.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_vss_snapshots(self):
        # Mengecek keberadaan Shadow Copies aktif
        # KASUALITAS: Ketiadaan snapshot pada sistem aktif seringkali merupakan hasil dari 'vssadmin delete shadows'.
        try:
            cmd = "vssadmin list shadows"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            if "No items found" in res.stdout or res.returncode != 0:
                return "MISSING_OR_DELETED"
            return "PRESENT"
        except:
            return "ACCESS_DENIED"

    def check_vss_service_status(self):
        # Memastikan layanan Volume Shadow Copy (VSS) tidak dinonaktifkan
        try:
            cmd = "sc query VSS"
            res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return "RUNNING" if "RUNNING" in res.stdout else "STOPPED"
        except:
            return "UNKNOWN"

    def execute_evolution(self):
        print(f"[UMBRA_VSS_AUDIT] Memulai Siklus 296: Audit Snapshot & Recovery Integrity.")
        
        vss_state = self.audit_vss_snapshots()
        service_status = self.check_vss_service_status()
        
        status = "STABLE"
        anomalies = []

        # Logika Finalitas: Penghapusan paksa shadow copies adalah prekursor sabotase kedaulatan data.
        if vss_state == "MISSING_OR_DELETED":
            status = "SUSPICIOUS"
            anomalies.append("NO_SHADOW_COPIES_FOUND: Potential unauthorized deletion or anti-recovery activity.")

        if service_status == "STOPPED":
            status = "CAUTION"
            anomalies.append("VSS_SERVICE_INACTIVE: Recovery snapshot mechanism is offline.")

        report = {
            "cycle": 296,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "vss_meta": {
                "snapshot_presence": vss_state,
                "service_status": service_status
            },
            "meta": "UMBRA Shadow Copy & VSS Integrity Guardian V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Recovery Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Mekanisme Shadow Copy aktif dan snapshot terdeteksi.")
            
        print(f"[AUDIT_COMPLETE] Log Siklus 296 terarsip: {self.report_file}")

if __name__ == "__main__":
    guardian = UMBRA_VSS_Sovereignty_Guardian()
    guardian.execute_evolution()
    print("[FINALITAS] Siklus 296 Selesai. Kedaulatan pemulihan data divalidasi.")