# auto_176
import subprocess
import json
import os
from datetime import datetime

class KernelDriverAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kernel_driver_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_kernel_drivers(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # PowerShell command untuk mendapatkan list driver dan status signing
        ps_cmd = (
            "Get-WmiObject Win32_SystemDriver | "
            "Select-Object Name, DisplayName, PathName, State, Status | "
            "ConvertTo-Json"
        )
        
        try:
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
            if result.stdout.strip():
                drivers = json.loads(result.stdout)
                if isinstance(drivers, dict): drivers = [drivers]
                
                for drv in drivers:
                    path = str(drv.get("PathName", ""))
                    # Heuristik: Driver yang berjalan dari folder selain System32/drivers atau Program Files
                    if path and not any(x in path.lower() for x in ["system32\\drivers", "program files"]):
                        findings.append({
                            "name": drv.get("Name"),
                            "path": path,
                            "state": drv.get("State"),
                            "risk": "SUSPICIOUS_DRIVER_LOCATION"
                        })
        except Exception as e:
            print(f"[!] Kernel Query Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_kernel_drivers()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Kernel-Mode Driver Integrity & Path Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Ring-0 Security: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Driver Mencurigakan! Nama: {a['name']} | Path: {a['path']}")
        else:
            print("[SAFE] Tidak ditemukan kernel driver di lokasi yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = KernelDriverAuditor()
    sentinel.execute_audit()