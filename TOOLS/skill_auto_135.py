# auto_135
import os
import json
import subprocess
from datetime import datetime

class KernelIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kernel_driver_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_loaded_drivers(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # Menggunakan driverquery untuk mendapatkan daftar driver yang berjalan
        try:
            cmd = "driverquery /v /fo csv"
            output = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            # Daftar driver BYOVD yang sering disalahgunakan (contoh: RTCore64, Capcom, dll)
            vulnerable_drivers = ["rtcore64", "capcom", "procexp", "speedfan", "winring0"]
            
            lines = output.stdout.splitlines()
            for line in lines[1:]: # Skip header
                data = line.replace('"', '').split(',')
                if len(data) > 1:
                    driver_name = data[0].lower()
                    display_name = data[1]
                    path = data[len(data)-1].lower()
                    
                    # Heuristik 1: Cek driver yang dikenal rentan
                    if any(v in driver_name for v in vulnerable_drivers):
                        findings.append({
                            "driver": driver_name,
                            "path": path,
                            "risk": "KNOWN_VULNERABLE_DRIVER_EXPLOIT"
                        })
                    
                    # Heuristik 2: Driver yang dimuat dari folder non-standar (Temp/Users)
                    if any(x in path for x in ["\\temp\\", "\\users\\", "desktop"]):
                        findings.append({
                            "driver": driver_name,
                            "path": path,
                            "risk": "SUSPICIOUS_LOAD_LOCATION"
                        })
        except Exception as e:
            print(f"[!] Error querying drivers: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.audit_loaded_drivers()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "audit_target": "Kernel-mode Driver Integrity"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Ring 0 Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Driver Berisiko Tinggi: {a['driver']} -> {a['path']}")
        else:
            print("[SAFE] Tidak ditemukan driver kernel yang mencurigakan atau rentan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KernelIntegritySentinel()
    sentinel.execute_audit()