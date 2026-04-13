# auto_199
import subprocess
import json
import os
import ctypes
from datetime import datetime

class UMBRA_BootSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.report_file = os.path.join(self.output_dir, "boot_integrity_v1.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def is_admin(self):
        return ctypes.windll.shell32.IsUserAnAdmin() != 0

    def check_secure_boot(self):
        print(f"[BOOT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = {}
        
        # Audit Secure Boot Status via PowerShell
        try:
            ps_cmd = "Confirm-SecureBootUEFI"
            result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True, shell=True)
            findings["secure_boot_enabled"] = "True" in result.stdout
        except Exception as e:
            findings["secure_boot_error"] = str(e)

        # Audit BCD (Boot Configuration Data) for unsigned/test loaders
        try:
            bcd_cmd = "bcdedit /enum {current}"
            bcd_res = subprocess.run(bcd_cmd, capture_output=True, text=True, shell=True)
            findings["no_integrity_checks"] = "nointegritychecks       Yes" in bcd_res.stdout
            findings["test_signing"] = "testsigning             Yes" in bcd_res.stdout
            findings["raw_bcd"] = bcd_res.stdout[:500] # Truncated
        except Exception as e:
            findings["bcd_error"] = str(e)

        return findings

    def execute_audit(self):
        if not self.is_admin():
            print("[!] FATAL: Audit kedaulatan boot memerlukan hak akses Administrator.")
            return

        boot_data = self.check_secure_boot()
        
        # Logika Kasualitas: Secure Boot OFF + NoIntegrityChecks ON = Rootkit Exposure
        status = "STABLE"
        anomalies = []

        if not boot_data.get("secure_boot_enabled"):
            status = "CAUTION"
            anomalies.append("SECURE_BOOT_DISABLED: System vulnerable to bootkits.")

        if boot_data.get("no_integrity_checks") or boot_data.get("test_signing"):
            status = "CRITICAL"
            anomalies.append("BOOT_LOADER_INTEGRITY_BYPASSED: Unsigned drivers allowed at boot.")

        report = {
            "cycle": 199,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "anomalies": anomalies,
            "raw_data": {
                "secure_boot": boot_data.get("secure_boot_enabled"),
                "integrity_checks": not boot_data.get("no_integrity_checks"),
                "test_mode": boot_data.get("test_signing")
            },
            "meta": "UEFI & Boot Configuration Sentinel V1"
        }

        with open(self.report_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Boot Integrity: {status}")
        if anomalies:
            for a in anomalies:
                print(f"[!] ALERT: {a}")
        else:
            print("[SAFE] Rantai kepercayaan boot (Chain of Trust) diverifikasi.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.report_file}")

if __name__ == "__main__":
    sentinel = UMBRA_BootSentinel()
    sentinel.execute_audit()
    print("[FINALITAS] Siklus 199 selesai. Kedaulatan firmware dalam observasi.")