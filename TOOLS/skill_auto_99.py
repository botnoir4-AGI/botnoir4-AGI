# auto_99
import subprocess
import json
import os
from datetime import datetime

class KernelIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kernel_driver_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def get_loaded_drivers(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        # Menggunakan driverquery untuk mendapatkan daftar driver yang aktif
        try:
            cmd = "driverquery /FO LIST"
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, shell=True)
            return result.stdout
        except Exception as e:
            return f"ERROR_DRIVER_QUERY: {str(e)}"

    def analyze_drivers(self, raw_data):
        anomalies = []
        if "Module Name:" not in raw_data:
            return anomalies

        # Daftar driver yang sering disalahgunakan dalam serangan BYOVD (Common Vulnerable Drivers)
        blacklist_keywords = ["rtc64", "procexp", "speedfan", "gdrv", "winring0", "capcom"]
        
        blocks = raw_data.split("\n\n")
        for block in blocks:
            lower_block = block.lower()
            if any(kw in lower_block for kw in blacklist_keywords):
                module_match = [line for line in block.splitlines() if "Module Name:" in line]
                path_match = [line for line in block.splitlines() if "Path:" in line]
                
                anomalies.append({
                    "module": module_match[0] if module_match else "Unknown",
                    "path": path_match[0] if path_match else "Unknown",
                    "risk": "POTENTIAL_BYOVD_VULNERABLE_DRIVER",
                    "context": "Driver diketahui memiliki kerentanan eksploitasi kernel."
                })
        return anomalies

    def execute_audit(self):
        raw_output = self.get_loaded_drivers()
        threats = self.analyze_drivers(raw_output)
        
        status = "CRITICAL" if threats else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": threats,
            "summary": "Kernel-level Driver Integrity & Vulnerability Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Subsystem Integrity: {status}")
        if threats:
            for t in threats:
                print(f"[!] ALERT: Vulnerable Driver Detected: {t['module']} | Path: {t['path']}")
        else:
            print("[SAFE] Tidak ditemukan driver kernel yang masuk dalam blacklist kerentanan umum.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KernelIntegritySentinel()
    sentinel.execute_audit()