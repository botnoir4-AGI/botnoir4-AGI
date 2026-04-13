# auto_63
import subprocess
import json
import os
import winreg
from datetime import datetime

class ShimIntegritySentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "shim_audit.json")
        self.shim_reg_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\AppCompatFlags\Custom"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def audit_shim_registry(self):
        print(f"[SHIM_AUDIT_INIT] {datetime.now().isoformat()}")
        custom_shims = []
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, self.shim_reg_path) as key:
                index = 0
                while True:
                    try:
                        subkey = winreg.EnumKey(key, index)
                        custom_shims.append({
                            "entry": subkey,
                            "location": "HKLM_CUSTOM_SHIM",
                            "risk": "POTENTIAL_API_HOOKING"
                        })
                        index += 1
                    except OSError:
                        break
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"[!] Registry Error: {str(e)}")
        return custom_shims

    def scan_sdb_files(self):
        sdb_findings = []
        apppatch_path = r"C:\Windows\AppPatch\Custom"
        if os.path.exists(apppatch_path):
            try:
                for file in os.listdir(apppatch_path):
                    if file.endswith(".sdb"):
                        full_path = os.path.join(apppatch_path, file)
                        sdb_findings.append({
                            "file": file,
                            "path": full_path,
                            "size": os.path.getsize(full_path),
                            "risk": "UNVERIFIED_DATABASE_SHIM"
                        })
            except Exception as e:
                print(f"[!] File Error: {str(e)}")
        return sdb_findings

    def execute_audit(self):
        reg_shims = self.audit_shim_registry()
        file_shims = self.scan_sdb_files()
        
        all_threats = reg_shims + file_shims
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": "WARNING" if all_threats else "SECURE",
            "findings": all_threats,
            "total_detections": len(all_threats)
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] Application Shim Integrity: {report['status']}")
        if all_threats:
            for t in all_threats:
                target = t.get("entry") or t.get("file")
                print(f"[!] ALERT: Custom Shim Terdeteksi: {target}")
        else:
            print("[SAFE] Tidak ditemukan Custom Shim Database atau entri registri AppCompat mencurigakan.")

        print(f"[AUDIT_COMPLETE] Log: {self.log_file}")

if __name__ == "__main__":
    sentinel = ShimIntegritySentinel()
    sentinel.execute_audit()