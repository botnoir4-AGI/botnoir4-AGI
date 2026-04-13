# auto_39
import subprocess
import json
import os
import csv
from datetime import datetime

class KernelDriverSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kernel_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_driver_list(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        try:
            # Menggunakan driverquery untuk mendapatkan daftar driver beserta informasi verifikasi
            # /si memberikan informasi apakah driver tersebut sudah ditandatangani
            cmd = "driverquery /si /fo CSV"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def analyze_drivers(self, raw_csv):
        anomalies = []
        lines = raw_csv.strip().splitlines()
        if not lines:
            return []

        # Parsing CSV manual karena header driverquery terkadang memiliki spasi
        reader = csv.DictReader(lines)
        
        for row in reader:
            # Mengakses kolom berdasarkan nama standard driverquery
            device_name = row.get("DeviceName", "Unknown")
            is_signed = row.get("IsSigned", "FALSE").upper()
            manufacturer = row.get("Manufacturer", "Unknown")
            
            # Heuristik: Driver tidak ditandatangani atau tanpa manufaktur resmi
            if is_signed == "FALSE" or manufacturer == "Unknown" or manufacturer == "":
                anomalies.append({
                    "device": device_name,
                    "signed": is_signed,
                    "manufacturer": manufacturer,
                    "risk": "UNSIGNED_OR_UNKNOWN_DRIVER"
                })
        
        return anomalies

    def execute_audit(self):
        raw_data = self.get_driver_list()
        if "ERROR" in raw_data:
            print(f"[!] Gagal Audit Kernel: {raw_data}")
            return

        threats = self.analyze_drivers(raw_data)
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "CRITICAL" if threats else "SECURE",
            "unverified_drivers": threats,
            "total_drivers_scanned": len(raw_data.splitlines()) - 1
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Integrity: {report['status']}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Driver '{t['device']}' TIDAK TERVERIFIKASI (Vendor: {t['manufacturer']})")
        else:
            print("[SAFE] Semua kernel drivers memiliki tanda tangan digital yang valid.")

        print(f"[AUDIT_COMPLETE] Report: {self.log_file}")

if __name__ == "__main__":
    sentinel = KernelDriverSentinel()
    sentinel.execute_audit()