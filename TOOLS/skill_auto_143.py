# auto_143
import os
import json
import winreg
import hashlib
from datetime import datetime

class ShimAuditor:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "shim_audit_report.json")
        self.shim_path = os.path.join(os.environ.get("SystemRoot", "C:\\Windows"), "AppPatch\\Custom")
        self.reg_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Custom"
        
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_custom_shims(self):
        print(f"[SHIM_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        # 1. Audit Filesystem for .sdb files
        if os.path.exists(self.shim_path):
            for file in os.listdir(self.shim_path):
                if file.endswith(".sdb"):
                    file_path = os.path.join(self.shim_path, file)
                    findings.append({
                        "source": "FILESYSTEM",
                        "path": file_path,
                        "risk": "SUSPICIOUS_CUSTOM_SHIM_DATABASE"
                    })

        # 2. Audit Registry for Shim Registrations
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.reg_path) as key:
                i = 0
                while True:
                    try:
                        app_name = winreg.EnumKey(key, i)
                        findings.append({
                            "source": "REGISTRY",
                            "application": app_name,
                            "risk": "REGISTERED_CUSTOM_SHIM"
                        })
                        i += 1
                    except OSError:
                        break
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"[!] Registry Error: {e}")
            
        return findings

    def execute_audit(self):
        anomalies = self.scan_custom_shims()
        status = "CRITICAL" if anomalies else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": anomalies,
            "meta": "Application Shim Infrastructure Audit"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] AppCompat Shim Integrity: {status}")
        if anomalies:
            for a in anomalies:
                loc = a.get("path") or a.get("application")
                print(f"[!] ALERT: Custom Shim Terdeteksi: {loc}")
        else:
            print("[SAFE] Tidak ditemukan Shim Database kustom yang mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = ShimAuditor()
    sentinel.execute_audit()