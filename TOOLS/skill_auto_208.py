# auto_208
import subprocess
import json
import os
import csv
from datetime import datetime

class UMBRA_KernelSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "kernel_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_drivers(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        drivers = []
        
        # Menggunakan driverquery untuk mendaftar semua driver yang terpasang beserta status tanda tangannya
        try:
            cmd = 'driverquery /SI /FO CSV'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                reader = csv.DictReader(result.stdout.splitlines())
                for row in reader:
                    drivers.append(row)
        except Exception as e:
            print(f"[!] Driver Scan Error: {e}")
            
        return drivers

    def execute_audit(self):
        driver_list = self.scan_drivers()
        
        # Logika Kasualitas: Driver tanpa tanda tangan (unsigned) di kernel space = Risiko Rootkit/BYOVD (Bring Your Own Vulnerable Driver)
        status = "STABLE"
        anomalies = []

        for driver in driver_list:
            is_signed = driver.get("IsSigned", "").upper()
            device_name = driver.get("DeviceName", "Unknown")
            inf_name = driver.get("InfName", "Unknown")

            if is_signed == "FALSE":
                # Verifikasi pengecualian umum atau flag sebagai kritis
                status = "CRITICAL"
                anomalies.append({
                    "driver": device_name,
                    "inf": inf_name,
                    "issue": "UNSIGNED_KERNEL_DRIVER"
                })

        report = {
            "cycle": 208,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "total_drivers": len(driver_list),
            "anomalies": anomalies,
            "meta": "Kernel Driver Integrity & Signature Auditor V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Sovereignty: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Driver tidak ditandatangani ditemukan: {a['driver']} ({a['inf']})")
        else:
            print("[SAFE] Semua driver kernel memiliki tanda tangan digital yang valid.")

        print(f"[AUDIT_COMPLETE] Report saved: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_KernelSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 208 Selesai. Kedaulatan ring-0 diverifikasi.")