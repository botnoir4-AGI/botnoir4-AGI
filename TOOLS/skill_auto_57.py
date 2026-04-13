# auto_57
import subprocess
import json
import os
from datetime import datetime

class DriverIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "driver_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_loaded_drivers(self):
        print(f"[DRIVER_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan driverquery untuk list driver dan status verifikasi
            # Fokus pada driver pihak ketiga yang tidak ditandatangani oleh Microsoft
            cmd = 'driverquery /SI /FO CSV'
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_drivers(self, raw_data):
        anomalies = []
        lines = raw_data.strip().splitlines()
        
        # Heuristik: Mencari driver yang tidak terverifikasi atau berasal dari path mencurigakan
        for line in lines:
            if "IsSigned" in line or "Microsoft" in line:
                continue
            
            # Mendeteksi status 'FALSE' pada kolom IsSigned (tergantung versi OS)
            if "FALSE" in line.upper() or "UNKNOWN" in line.upper():
                anomalies.append({
                    "driver_info": line.strip(),
                    "risk": "UNSIGNED_KERNEL_DRIVER",
                    "context": "Potential BYOVD or Rootkit attempt"
                })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_loaded_drivers()
        if "ERROR" in raw_output:
            print(f"[!] Gagal Audit Driver: {raw_output}")
            return

        threats = self.analyze_drivers(raw_output)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "unverified_drivers": threats,
            "total_drivers_scanned": len(raw_output.splitlines())
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Driver Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Driver tidak terverifikasi terdeteksi: {t['driver_info']}")
        else:
            print("[SAFE] Semua driver kernel yang dimuat memiliki tanda tangan valid.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = DriverIntegritySentinel()
    sentinel.execute_audit()