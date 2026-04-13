# auto_115
import subprocess
import json
import os
import winreg
from datetime import datetime

class BootIntegrityAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "boot_integrity_report.json")
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_boot_execute(self):
        print(f"[BOOT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        path = r"SYSTEM\CurrentControlSet\Control\Session Manager"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                value, _ = winreg.QueryValueEx(key, "BootExecute")
                # Standar Windows: autocheck autochk *
                if isinstance(value, list):
                    content = " ".join(value)
                else:
                    content = str(value)
                
                if "autocheck autochk *" not in content or len(content) > 30:
                    findings.append({
                        "type": "SUSPICIOUS_BOOT_EXECUTE",
                        "content": content,
                        "risk": "HIGH_PERSISTENCE_ROOTKIT"
                    })
        except Exception as e:
            print(f"[!] Registry Error: {str(e)}")
        return findings

    def get_bcd_entries(self):
        try:
            # Menggunakan bcdedit untuk melihat konfigurasi boot
            cmd = "bcdedit /enum all"
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            # Heuristik: Cari referensi ke path file di luar \Windows\System32
            suspicious_paths = []
            if result.stdout:
                lines = result.stdout.splitlines()
                for line in lines:
                    if "path" in line.lower() and "system32" not in line.lower() and "winload" not in line.lower():
                        suspicious_paths.append(line.strip())
            return suspicious_paths
        except Exception as e:
            return [f"ERROR_BCEDIT: {str(e)}"]

    def execute_audit(self):
        boot_exec = self.audit_boot_execute()
        bcd_anomalies = self.get_bcd_entries()
        
        status = "CRITICAL" if boot_exec or bcd_anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "boot_execute_findings": boot_exec,
            "bcd_anomalies": bcd_anomalies,
            "summary": "Firmware & Boot Configuration Integrity Check"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Boot Subsystem Integrity: {status}")
        if status == "CRITICAL":
            if boot_exec:
                print(f"[!] ALERT: BootExecute Dimanipulasi: {boot_exec[0]['content']}")
            if bcd_anomalies:
                print(f"[!] ALERT: Entri BCD Mencurigakan: {bcd_anomalies[0]}")
        else:
            print("[SAFE] Rantai Boot (BCD/SessionManager) bersih dari anomali.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    auditor = BootIntegrityAuditor()
    auditor.execute_audit()