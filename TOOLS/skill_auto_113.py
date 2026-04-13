# auto_113
import os
import json
import subprocess
from datetime import datetime

class KernelCallbackSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kernel_callback_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_driver_list(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        # Mengidentifikasi driver yang tidak ditandatangani atau berasal dari direktori temp
        # Ini adalah proksi untuk mendeteksi driver yang mungkin memasang callback hook
        try:
            cmd = 'driverquery /v /fo csv'
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR: {str(e)}"

    def execute_audit(self):
        raw_drivers = self.check_driver_list()
        anomalies = []
        
        # Heuristik: Mencari driver di jalur yang mencurigakan (bukan System32\drivers)
        lines = raw_drivers.splitlines()
        for line in lines:
            if "C:\\Windows\\System32\\drivers" not in line and "C:\\" in line:
                anomalies.append({
                    "driver_entry": line,
                    "risk": "NON_STANDARD_DRIVER_PATH",
                    "note": "Potensi driver pembawa Callback Hook terdeteksi di lokasi tidak standar."
                })

        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "methodology": "Passive Kernel Driver Enumeration & Path Analysis"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Callback Integrity: {status}")
        if anomalies:
            for a in anomalies[:3]: # Limit output
                print(f"[!] ALERT: Driver Mencurigakan: {a['driver_entry'][:100]}...")
        else:
            print("[SAFE] Tidak ditemukan driver di jalur eksekusi yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KernelCallbackSentinel()
    sentinel.execute_audit()