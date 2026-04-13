# auto_81
import os
import json
import winreg
import subprocess
from datetime import datetime

class ShimIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "shim_audit_results.json")
        self.shim_paths = [
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Custom",
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\InstalledSDB"
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def scan_registry_shims(self):
        print(f"[SHIM_AUDIT_INIT] {datetime.now().isoformat()}")
        detected_shims = []
        for path in self.shim_paths:
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                    i = 0
                    while True:
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            detected_shims.append({"path": path, "entry": subkey_name, "type": "REGISTRY"})
                            i += 1
                        except OSError:
                            break
            except FileNotFoundError:
                continue
        return detected_shims

    def scan_sdb_files(self):
        sdb_findings = []
        custom_sdb_path = r"C:\Windows\AppPatch\Custom"
        if os.path.exists(custom_sdb_path):
            files = [f for f in os.listdir(custom_sdb_path) if f.endswith(".sdb")]
            for file in files:
                sdb_findings.append({"file": file, "path": custom_sdb_path, "type": "FILE_SYSTEM"})
        return sdb_findings

    def execute_audit(self):
        reg_data = self.scan_registry_shims()
        file_data = self.scan_sdb_files()
        all_findings = reg_data + file_data
        
        status = "CRITICAL" if all_findings else "SECURE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "findings": all_findings,
            "summary": f"Detected {len(all_findings)} custom shim entries/files"
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Shim Engine Integrity: {status}")
        if all_findings:
            for item in all_findings:
                name = item.get("entry") or item.get("file")
                print(f"[!] ALERT: Custom Shim Database terdeteksi: {name}")
        else:
            print("[SAFE] Tidak ditemukan Custom Shim Database mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log eksekusi: {self.log_file}")

if __name__ == "__main__":
    sentinel = ShimIntegritySentinel()
    sentinel.execute_audit()