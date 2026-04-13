# auto_87
import os
import json
import winreg
from datetime import datetime

class AppInitSentinel:
    def __init__(self):
        self.output_dir = r"C:\UMBRA_CORE\TOOLS"
        self.log_file = os.path.join(self.output_dir, "appinit_audit.json")
        self.reg_paths = [
            r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows",
            r"SOFTWARE\Wow6432Node\Microsoft\Windows NT\CurrentVersion\Windows"
        ]
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def check_appinit_registry(self):
        print(f"[APPINIT_AUDIT_INIT] {datetime.now().isoformat()}")
        findings = []
        
        for path in self.reg_paths:
            try:
                with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                    # Cek nilai AppInit_DLLs
                    try:
                        dlls, _ = winreg.QueryValueEx(key, "AppInit_DLLs")
                        load_enabled, _ = winreg.QueryValueEx(key, "LoadAppInit_DLLs")
                        
                        if dlls.strip() or load_enabled == 1:
                            findings.append({
                                "registry_path": path,
                                "dll_list": dlls,
                                "enabled": bool(load_enabled),
                                "risk": "CRITICAL_GLOBAL_INJECTION_VECTOR"
                            })
                    except FileNotFoundError:
                        continue
            except Exception as e:
                print(f"[!] Registry Access Error at {path}: {str(e)}")
                
        return findings

    def execute_audit(self):
        threats = self.check_appinit_registry()
        
        status = "CRITICAL" if any(t['dll_list'].strip() for t in threats) else "STABLE"
        
        report = {
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "detected_threats": threats,
            "remediation": "Disable LoadAppInit_DLLs and clear AppInit_DLLs string if unknown."
        }

        with open(self.log_file, 'w') as f:
            json.dump(report, f, indent=4)

        print(f"[STATUS] AppInit_DLLs Integrity: {status}")
        if threats and status == "CRITICAL":
            for t in threats:
                if t['dll_list'].strip():
                    print(f"[!] ALERT: Global Injection DLL detected: {t['dll_list']} in {t['registry_path']}")
        else:
            print("[SAFE] Tidak ditemukan DLL berbahaya yang terdaftar di AppInit_DLLs.")

        print(f"[AUDIT_COMPLETE] Log stored at: {self.log_file}")

if __name__ == "__main__":
    sentinel = AppInitSentinel()
    sentinel.execute_audit()