# auto_169
import os
import json
import winreg
import subprocess
from datetime import datetime

class ShimAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "shim_audit_results.json")
        self.shim_reg_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Custom"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_custom_shims(self):
        print(f"[SHIM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        try:
            # 1. Audit Registry for Custom SDB entries
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.shim_reg_path) as key:
                i = 0
                while True:
                    try:
                        app_name = winreg.EnumKey(key, i)
                        findings.append({
                            "type": "REGISTRY_CUSTOM_SHIM",
                            "application": app_name,
                            "risk": "POTENTIAL_APP_HIJACKING"
                        })
                        i += 1
                    except OSError:
                        break
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"[!] Registry Error: {e}")

        # 2. Check for SDB files in System32\AppPatch\Custom
        sdb_path = os.path.join(os.environ['SystemRoot'], "System32", "AppPatch", "Custom")
        if os.path.exists(sdb_path):
            files = [f for f in os.listdir(sdb_path) if f.endswith(".sdb")]
            for f in files:
                findings.append({
                    "type": "FILE_CUSTOM_SDB",
                    "path": os.path.join(sdb_path, f),
                    "risk": "UNVERIFIED_COMPATIBILITY_DB"
                })

        return findings

    def execute_audit(self):
        anomalies = self.scan_custom_shims()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Application Compatibility Shim Engine Integrity Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Shim Engine Persistence: {status}")
        if anomalies:
            for a in anomalies:
                target = a.get("application") or a.get("path")
                print(f"[!] ALERT: Custom Shim Detected -> {target}")
        else:
            print("[SAFE] Tidak ditemukan Shim Database kustom yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    auditor = ShimAuditor()
    auditor.execute_audit()