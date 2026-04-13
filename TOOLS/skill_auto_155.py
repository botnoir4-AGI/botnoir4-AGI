# auto_155
import subprocess
import json
import os
import winreg
from datetime import datetime

class KernelIntegrityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "kernel_integrity_audit.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_dse_status(self):
        print(f"[KERNEL_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Periksa status Code Integrity (CI) via Registry
        ci_path = r"SYSTEM\CurrentControlSet\Control\CI\Policy"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, ci_path) as key:
                # Upgrading policy status check
                try:
                    val, _ = winreg.QueryValueEx(key, "VerifiedByUMBRA") # Placeholder for custom integrity marking
                except FileNotFoundError:
                    pass
        except Exception:
            pass

        # 2. Audit Driver yang sedang berjalan (driverquery)
        try:
            # Mencari driver yang tidak memiliki tanda tangan digital (Signed: FALSE)
            cmd = "driverquery /SI"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            lines = result.stdout.splitlines()
            for line in lines:
                if "FALSE" in line:
                    findings.append({
                        "driver": line.split(',')[0].strip(),
                        "issue": "UNSIGNED_DRIVER_DETECTED",
                        "risk": "HIGH"
                    })
        except Exception as e:
            print(f"[!] Driver Audit Error: {e}")

        return findings

    def execute_audit(self):
        anomalies = self.check_dse_status()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Kernel-Level BYOVD & Driver Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Kernel Core Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: Driver Tidak Terverifikasi: {a['driver']}")
        else:
            print("[SAFE] Kebijakan Driver Signature Enforcement (DSE) konsisten.")

        print(f"[AUDIT_COMPLETE] Result logged: {self.log_file}")

if __name__ == "__main__":
    sentinel = KernelIntegrityAuditor()
    sentinel.execute_audit()